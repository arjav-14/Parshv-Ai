html = open(r'c:\Users\arjav\Desktop\appa_tts\static\index.html', encoding='utf-8').read()
checks = {
    'studio section': 'id="studio"' in html,
    'voice-grid': 'id="voice-grid"' in html,
    'audio-player': 'id="audio-player"' in html,
    'app.js ref': '/static/app.js' in html,
    'styles.css ref': '/static/styles.css' in html,
    'voices section': 'id="voices"' in html,
    'tts-text textarea': 'id="tts-text"' in html,
    'synthesize onclick': 'onclick="synthesize()"' in html,
}
for k, v in checks.items():
    print(f"  {k}: {'OK' if v else 'MISSING'}")

lines = html.count('\n')
print(f"\nTotal lines: {lines} (was 1646)")
