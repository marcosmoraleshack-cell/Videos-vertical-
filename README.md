# OpenVideo Studio

Open-source, local-first command-line tool for turning a JSON storyboard and images into captioned MP4 videos. Designed for short-form educational content and creators who want a reproducible workflow without a subscription or cloud API.

## Features (v0.1.0)

- 4:5 (1080 × 1350) by default; configurable even dimensions and frame rate.
- Smooth zoom in/out or fixed camera for each image.
- Scene captions embedded in video and exported as SRT; timing follows the storyboard, not speech recognition.
- Optional local narration or music file; audio is padded or trimmed to the video.
- H.264 MP4, YUV420p and fast-start playback. No API keys required.

## Getting started

Install Python 3.10+ and FFmpeg with libx264 and libass on PATH. Use images and audio you own or have permission to use.

```sh
python examples/make_demo.py
python openvideo.py examples/demo.json -o demo.mp4
python -m unittest discover -s tests -v
```

Create a JSON project similar to `examples/demo.json`. All media paths are relative to the project JSON. Set `audio` to a local audio file if needed. Set `burn_captions` to `false` to export captions separately. Example:

```json
{
  "width": 1080,
  "height": 1350,
  "fps": 30,
  "audio": "narration.wav",
  "scenes": [
    {"image": "photo.jpg", "duration": 5, "caption": "Your story", "motion": "in"}
  ]
}
```

## Español

Herramienta local para convertir un guion JSON, fotografías y narración opcional en videos MP4 con movimiento de cámara y subtítulos. No requiere cuenta ni API. Genera la demo con los comandos anteriores. Para crear tus propios videos cambia las rutas de las imágenes, textos y duración de cada escena. Los subtítulos siguen el guion; no se sincronizan por reconocimiento de voz.

## Limitations and roadmap

This is an initial prototype, not a full 3D editor. Planned work: true depth-layer parallax, Blender and Remotion adapters, optional TTS adapters (including ElevenLabs), word-level captions and a visual storyboard editor. These are not implemented yet. No user/adoption metrics are claimed.

## Contributing

Please open an issue with reproducible steps before major changes. Include tests for bug fixes. See CONTRIBUTING.md.

MIT license. FFmpeg is a separately installed external dependency and has its own licensing terms.
