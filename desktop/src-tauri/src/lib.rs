use std::io::Write;
use std::process::{Command, Stdio};
use std::path::PathBuf;
use tauri::Manager;

fn project_dir() -> PathBuf {
    let mut dir = std::env::current_exe().unwrap();
    // During development, the exe is in desktop/src-tauri/target/debug/
    // We need to go up to video-automation/
    if dir.ends_with("debug") || dir.ends_with("release") {
        // Try to find project root by looking for video-automation marker
        for _ in 0..6 {
            dir.pop();
            if dir.join("scripts").join("desktop_bridge.py").exists() {
                return dir;
            }
        }
    }
    // Fallback: assume CWD is project root
    std::env::current_dir().unwrap_or_default()
}

fn run_python(script: &str) -> Result<String, String> {
    let project = project_dir();
    let bridge = project.join("scripts").join("desktop_bridge.py");
    let output = Command::new("python")
        .arg(bridge.to_str().unwrap())
        .arg(script)
        .current_dir(&project)
        .output()
        .map_err(|e| format!("Failed to run Python: {}", e))?;

    if output.status.success() {
        let stdout = String::from_utf8_lossy(&output.stdout).to_string();
        Ok(stdout)
    } else {
        let stderr = String::from_utf8_lossy(&output.stderr).to_string();
        Err(format!("Python error: {}", stderr))
    }
}

#[tauri::command]
fn run_pipeline() -> String {
    match run_python("run_pipeline") {
        Ok(output) => output.trim().to_string(),
        Err(e) => format!(r#"{{"status":"error","message":"{}"}}"#, e),
    }
}

#[tauri::command]
fn get_latest_results() -> String {
    match run_python("get_latest_results") {
        Ok(output) => output.trim().to_string(),
        Err(e) => format!(r#"{{"status":"error","message":"{}"}}"#, e),
    }
}

#[tauri::command]
fn get_content_items() -> String {
    match run_python("get_content_items") {
        Ok(output) => output.trim().to_string(),
        Err(_) => "[]".to_string(),
    }
}

#[tauri::command]
fn get_cost_report() -> String {
    match run_python("get_cost_report") {
        Ok(output) => output.trim().to_string(),
        Err(_) => r#"{"totalCost":0,"byAgent":[],"averagePerVideo":0}"#.to_string(),
    }
}

#[tauri::command]
fn save_config(config_json: String) -> String {
    let project = project_dir();
    let bridge = project.join("scripts").join("desktop_bridge.py");
    let mut child = match Command::new("python")
        .arg(bridge.to_str().unwrap())
        .arg("save_config")
        .current_dir(&project)
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
    {
        Ok(c) => c,
        Err(e) => return format!(r#"{{"status":"error","message":"{}"}}"#, e),
    };

    if let Some(mut stdin) = child.stdin.take() {
        let _ = stdin.write_all(config_json.as_bytes());
    }

    let output = child.wait_with_output().unwrap_or_default();
    if output.status.success() {
        String::from_utf8_lossy(&output.stdout).trim().to_string()
    } else {
        let stderr = String::from_utf8_lossy(&output.stderr).to_string();
        format!(r#"{{"status":"error","message":"{}"}}"#, stderr)
    }
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    tauri::Builder::default()
        .plugin(tauri_plugin_shell::init())
        .setup(|app| {
            let window = app.get_webview_window("main").unwrap();
            window.set_title("AI Video Factory").ok();
            Ok(())
        })
        .invoke_handler(tauri::generate_handler![
            run_pipeline,
            get_latest_results,
            get_content_items,
            get_cost_report,
            save_config,
        ])
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}
}
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    tauri::Builder::default()
        .plugin(tauri_plugin_shell::init())
        .setup(|app| {
            let window = app.get_webview_window("main").unwrap();
            window.set_title("AI Video Factory").ok();
            Ok(())
        })
        .invoke_handler(tauri::generate_handler![
            run_pipeline,
            get_latest_results,
            get_content_items,
            get_cost_report,
        ])
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}
