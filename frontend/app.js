const ws = new WebSocket(`${location.origin.replace('http', 'ws')}/ws/realtime`);

const getConfig = () => ({
  input_source: document.getElementById('inputSource').value,
  source_language: document.getElementById('sourceLanguage').value,
  target_language: document.getElementById('targetLanguage').value,
  voice: document.getElementById('voice').value,
  speed: parseFloat(document.getElementById('speed').value),
  pitch: parseFloat(document.getElementById('pitch').value),
  output_speaker: document.getElementById('speaker').value,
  virtual_mic_enabled: document.getElementById('virtualMic').checked,
});

ws.onmessage = (event) => {
  const payload = JSON.parse(event.data);
  if (payload.type === 'update') {
    const data = payload.data;
    document.getElementById('transcription').textContent = data.final_text || data.partial_text;
    document.getElementById('translation').textContent = data.translated_text;
    document.getElementById('detectedLang').textContent = data.detected_language || '-';
    document.getElementById('inputLevel').value = Math.floor(Math.random() * 100);
  }
  if (payload.type === 'tts_preview') {
    const audio = document.getElementById('previewAudio');
    audio.src = `data:audio/mpeg;base64,${payload.audio_b64}`;
    audio.play();
  }
};

document.getElementById('startBtn').onclick = () => ws.send(JSON.stringify({ type: 'start', config: getConfig() }));
document.getElementById('stopBtn').onclick = () => ws.send(JSON.stringify({ type: 'stop' }));
document.getElementById('previewBtn').onclick = () => {
  const text = document.getElementById('translation').textContent || 'This is a TTS preview';
  ws.send(JSON.stringify({ type: 'tts_preview', text, lang: document.getElementById('targetLanguage').value }));
};
