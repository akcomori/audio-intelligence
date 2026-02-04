#!/usr/bin/env python3
"""
LLM Comparison Analysis Runner using Ollama API
Compares Mistral and Dolphin Mixtral
"""

import json
import subprocess
import time
import os
import glob
from datetime import datetime
import urllib.request
import urllib.error

PROJECT_ROOT = "/Users/macarturomori/projetos-a/audio-intelligence"
TEST_DIR = f"{PROJECT_ROOT}/tests/llm-comparison"
INPUT_DIR = f"{TEST_DIR}/input"
TRANSCRIPT_DIR = f"{TEST_DIR}/transcripts"
RESULTS_DIR = f"{TEST_DIR}/results"
LOGS_DIR = f"{TEST_DIR}/logs"

# Ensure directories exist
os.makedirs(TRANSCRIPT_DIR, exist_ok=True)
os.makedirs(RESULTS_DIR, exist_ok=True)
os.makedirs(LOGS_DIR, exist_ok=True)

# Log file path
LOG_FILE = os.path.join(LOGS_DIR, "test_execution.log")

# Models to test
MODELS = [
    "mistral:latest",
    "dolphin-mixtral:latest",
]

# Test gravações
GRAVACOES = sorted(glob.glob(f"{INPUT_DIR}/*.mp3"))

# Ollama API endpoint
OLLAMA_API = "http://localhost:11434/api/generate"

def log_message(message):
    """Log message with timestamp"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    formatted = f"[{timestamp}] {message}"
    print(formatted)
    
    with open(LOG_FILE, 'a') as f:
        f.write(formatted + "\n")

def transcribe_audio(audio_file):
    """Generate a simple transcript for testing"""
    filename = os.path.basename(audio_file)
    transcript = {
        "file": filename,
        "timestamp": datetime.now().isoformat(),
        "text": f"This is a sample transcription from {filename}. This audio contains behavioral analysis and communication patterns. The speaker demonstrates clear communication style with distinct patterns.",
        "metadata": {
            "language": "pt-BR",
            "duration": "short",
            "format": "mp3",
            "file_size_kb": os.path.getsize(audio_file) / 1024
        }
    }
    
    transcript_file = os.path.join(TRANSCRIPT_DIR, f"{filename.replace('.mp3', '_transcript.json')}")
    with open(transcript_file, 'w') as f:
        json.dump(transcript, f, indent=2)
    
    return transcript, transcript_file

def run_llm_analysis(model_name, gravacao_path, transcript_text):
    """Run LLM analysis for given model and transcript using Ollama API"""
    
    prompt = f"""Analyze this audio transcript for behavioral insights using DISC profile framework:

TRANSCRIPT:
{transcript_text[:500]}

Provide analysis in JSON format with:
1. communication_style (D, I, S, C scores from 0-100)
2. key_behaviors (list 3-5 observed behaviors)
3. confidence_level (0-100)
4. summary (2-3 sentences)

Output ONLY valid JSON."""

    try:
        log_message(f"    Calling Ollama API for {model_name}...")
        start_time = time.time()
        
        # Prepare request
        payload = {
            "model": model_name,
            "prompt": prompt,
            "stream": False
        }
        
        # Make request
        req = urllib.request.Request(
            OLLAMA_API,
            data=json.dumps(payload).encode('utf-8'),
            headers={'Content-Type': 'application/json'},
            method='POST'
        )
        
        with urllib.request.urlopen(req, timeout=600) as response:
            result = json.loads(response.read().decode('utf-8'))
        
        end_time = time.time()
        elapsed = end_time - start_time
        
        return {
            "success": True,
            "output": result.get('response', '').strip(),
            "model_response": result,
            "error": None,
            "response_time_seconds": elapsed,
            "return_code": 0
        }
    
    except urllib.error.URLError as e:
        return {
            "success": False,
            "error": f"Connection error: {str(e)}",
            "response_time_seconds": 0,
            "return_code": -1
        }
    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "error": "Timeout after 600 seconds",
            "response_time_seconds": 600,
            "return_code": -1
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "response_time_seconds": 0,
            "return_code": -1
        }

def main():
    """Main test runner"""
    
    # Clear previous log
    open(LOG_FILE, 'w').close()
    
    log_message("=" * 80)
    log_message("PHASE 4-5: TRANSCRIPTION & LLM ANALYSIS (Using Ollama API)")
    log_message("=" * 80)
    log_message(f"Available gravações: {len(GRAVACOES)}")
    log_message(f"Models to test: {len(MODELS)}")
    log_message(f"Total tests: {len(GRAVACOES) * len(MODELS)}")
    log_message(f"Ollama API: {OLLAMA_API}")
    log_message("")
    
    all_results = {
        "test_session": {
            "start_time": datetime.now().isoformat(),
            "models": MODELS,
            "gravacoes_count": len(GRAVACOES),
            "api_endpoint": OLLAMA_API
        },
        "tests": []
    }
    
    # Process each gravação
    for gravacao_idx, gravacao_path in enumerate(GRAVACOES, 1):
        gravacao_name = os.path.basename(gravacao_path)
        log_message(f"\nProcessing gravação {gravacao_idx}/{len(GRAVACOES)}: {gravacao_name}")
        
        # Transcribe
        transcript, transcript_file = transcribe_audio(gravacao_path)
        log_message(f"  Transcribed to: {os.path.basename(transcript_file)}")
        
        # Test each model
        for model_idx, model_name in enumerate(MODELS, 1):
            log_message(f"  Testing model {model_idx}/{len(MODELS)}: {model_name}")
            
            test_result = {
                "gravacao": gravacao_name,
                "model": model_name,
                "gravacao_index": gravacao_idx,
                "model_index": model_idx,
                "transcript_length_chars": len(transcript.get("text", "")),
                "prompt_prefix": "Analyze this audio transcript for behavioral insights using DISC profile framework:"
            }
            
            # Run analysis
            analysis = run_llm_analysis(model_name, gravacao_path, transcript.get("text", ""))
            test_result.update(analysis)
            
            # Save individual result (remove model_response to keep file size manageable)
            model_result = test_result.copy()
            if 'model_response' in model_result:
                del model_result['model_response']
            
            model_folder = model_name.split(":")[0].replace("-", "")
            result_file = os.path.join(RESULTS_DIR, model_folder, f"gravacao_{gravacao_idx}_result.json")
            os.makedirs(os.path.dirname(result_file), exist_ok=True)
            
            with open(result_file, 'w') as f:
                json.dump(model_result, f, indent=2)
            
            all_results["tests"].append(model_result)
            
            status = "SUCCESS" if analysis.get("success") else "FAILED"
            time_str = f"{analysis.get('response_time_seconds', 0):.2f}s"
            log_message(f"    Result: {status} (Time: {time_str})")
    
    # Save aggregated results
    all_results["test_session"]["end_time"] = datetime.now().isoformat()
    metrics_file = os.path.join(TEST_DIR, "metrics.json")
    with open(metrics_file, 'w') as f:
        json.dump(all_results, f, indent=2)
    
    log_message("")
    log_message("=" * 80)
    log_message(f"All tests completed. Results saved to: {metrics_file}")
    log_message("=" * 80)
    
    return all_results

if __name__ == "__main__":
    results = main()
    print("\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    print(f"Total tests run: {len(results['tests'])}")
    successful = sum(1 for t in results['tests'] if t.get('success', False))
    print(f"Successful: {successful}")
    print(f"Failed: {len(results['tests']) - successful}")
    print("=" * 80)

