use std::io::{BufRead, BufReader, Write};
use std::path::Path;
use std::process::{Child, ChildStdin, Command, Stdio};
use std::sync::mpsc::{self, Receiver};
use std::time::Duration;

pub struct Engine {
    child: Child,
    input: Option<ChildStdin>,
    output: Receiver<String>,
    cold: bool,
}

impl Engine {
    pub fn spawn(path: &Path) -> Result<Self, String> {
        let mut command = Command::new(path);
        #[cfg(windows)]
        {
            use std::os::windows::process::CommandExt;
            command.creation_flags(0x08000000); // CREATE_NO_WINDOW
        }
        let mut child = command
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .stderr(Stdio::inherit())
            .spawn()
            .map_err(|e| format!("Démarrage du moteur impossible ({e})"))?;
        let input = child.stdin.take().ok_or("stdin indisponible")?;
        let stdout = child.stdout.take().ok_or("stdout indisponible")?;
        let (sender, output) = mpsc::sync_channel(1);
        std::thread::spawn(move || {
            for line in BufReader::new(stdout).lines().map_while(Result::ok) {
                if line.len() > 262144 || sender.send(line).is_err() {
                    break;
                }
            }
        });
        Ok(Self {
            child,
            input: Some(input),
            output,
            cold: true,
        })
    }

    pub fn request(&mut self, line: &str) -> Result<String, String> {
        if line.len() >= 4096 || line.contains(['\n', '\r']) {
            return Err("Trame invalide".into());
        }
        let input = self.input.as_mut().ok_or("Moteur arrêté")?;
        writeln!(input, "{line}")
            .and_then(|_| input.flush())
            .map_err(|_| "Moteur déconnecté")?;
        let seconds = if self.cold { 35 } else { 4 };
        self.cold = false;
        self.output
            .recv_timeout(Duration::from_secs(seconds))
            .map_err(|_| "Moteur déconnecté ou délai dépassé".to_owned())
    }
}

impl Drop for Engine {
    fn drop(&mut self) {
        use std::{thread, time::Instant};
        // Send EOF before resorting to termination so one-file extraction is cleaned up.
        drop(self.input.take());
        let start = Instant::now();
        while start.elapsed() < Duration::from_millis(750) {
            if let Ok(Some(_)) = self.child.try_wait() {
                return;
            }
            thread::sleep(Duration::from_millis(15));
        }
        let _ = self.child.kill();
        let _ = self.child.wait();
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn embedded_engine_round_trip() {
        let path = std::env::var("CREATURELAB_TEST_BINARY").expect("run scripts/test_bridge.py");
        let mut engine = Engine::spawn(Path::new(&path)).unwrap();
        assert!(engine.request("{}\n{}").is_err());
        let request = r#"{"type":"engine.health","protocol_version":1,"timestamp":0,"request_id":"rust","payload":{}}"#;
        let health = engine.request(request).unwrap();
        assert!(health.contains(r#""type":"engine.ready""#));
        assert!(health.contains(r#""motors":8"#));
        let frame = engine.request(&request.replace("engine.health", "experiment.step")).unwrap();
        assert!(frame.contains(r#""type":"creature.pose""#));
        assert!(frame.contains(r#""ticks":1"#));
        assert!(frame.contains(r#""request_id":"rust""#));
    }
}
