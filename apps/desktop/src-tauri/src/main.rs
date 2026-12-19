#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

mod bridge;

use bridge::Engine;
use std::sync::{Arc, Mutex};

type Service = Arc<Mutex<Option<Engine>>>;

fn call(service: &Service, line: &str) -> Result<String, String> {
    let mut slot = service.lock().map_err(|_| "Moteur indisponible")?;
    if slot.is_none() {
        let mut path = std::env::current_exe().map_err(|_| "Exécutable introuvable")?;
        path.set_file_name(format!("creaturelab-engine{}", std::env::consts::EXE_SUFFIX));
        *slot = Some(Engine::spawn(&path)?);
    }
    let result = slot.as_mut().ok_or("Moteur absent")?.request(line);
    if result.is_err() {
        *slot = None;
    }
    result
}

#[tauri::command]
async fn exchange(line: String, state: tauri::State<'_, Service>) -> Result<String, String> {
    let service = Arc::clone(state.inner());
    tauri::async_runtime::spawn_blocking(move || call(&service, &line))
        .await
        .map_err(|_| "Erreur du processus de calcul".to_owned())?
}

fn main() {
    let service: Service = Arc::default();
    tauri::Builder::default()
        .manage(Arc::clone(&service))
        .invoke_handler(tauri::generate_handler![exchange])
        .on_window_event(move |_, event| {
            if matches!(event, tauri::WindowEvent::Destroyed) {
                if let Ok(mut slot) = service.lock() {
                    *slot = None;
                }
            }
        })
        .run(tauri::generate_context!())
        .expect("CreatureLab desktop startup failed");
}
