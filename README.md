# Video Editor - GStreamer + FFmpeg

Software editing video profesional untuk menggabungkan 1 video dengan multiple audio tracks menggunakan metode looping video. Aplikasi ini dibangun dengan GStreamer dan FFmpeg dengan fitur timeline dan monitor editing real-time.

## 📋 Fitur Utama

### Core Features
- **Video Looping** - Mengulang 1 video source untuk mencocokkan durasi total audio
- **Multi-Audio Tracks** - Mendukung multiple audio tracks (musik, SFX, narasi, dll)
- **Timeline Editor** - Interface timeline visual untuk mengatur tracks dan timing
- **Live Monitor** - Preview real-time dengan quality hingga 1080p
- **Audio Mixing** - Mixing dan leveling audio tracks dengan visual waveform
- **Export** - Render output ke berbagai format (MP4, WebM, MKV)

### Advanced Features
- Audio synchronization dan tempo matching
- Keyframe animation (brightness, volume, position)
- Fade in/out effects
- Time stretching dan pitch correction
- Audio noise reduction
- Color correction basic

## 🏗️ Arsitektur Sistem

```
┌─────────────────────────────────────────────────────┐
│              UI Layer (Qt/GTK+)                     │
│  - Timeline Widget                                  │
│  - Video Monitor                                    │
│  - Audio Mixer Panel                                │
│  - Properties Panel                                 │
└──────────────────┬──────────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────────┐
│          Engine Layer (Python/C++)                  │
│  - Project Manager                                  │
│  - Timeline Manager                                 │
│  - Audio Engine                                     │
│  - Video Engine                                     │
└──────────────────┬──────────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────────┐
│       Multimedia Layer (GStreamer + FFmpeg)         │
│  - Video Pipeline                                   │
│  - Audio Pipeline                                   │
│  - Rendering Engine                                 │
│  - Format Conversion                                │
└─────────────────────────────────────────────────────┘
```

## 🛠️ Tech Stack

| Component | Technology |
|-----------|----------|
| **Backend** | Python 3.9+ / C++ (GStreamer bindings) |
| **Multimedia** | GStreamer 1.20+, FFmpeg 5.0+ |
| **UI Framework** | PyQt6 atau GTK+ |
| **Audio Processing** | GStreamer Audio, SoundFile |
| **Project Format** | JSON (metadata), SQLite (cache) |
| **OS Support** | Linux, Windows, macOS |

## 📁 Project Structure

```
video-editor-gstreamer/
├── src/
│   ├── core/
│   │   ├── project_manager.py      # Project handling
│   │   ├── timeline.py              # Timeline logic
│   │   ├── audio_engine.py          # Audio mixing
│   │   └── video_engine.py          # Video processing
│   ├── ui/
│   │   ├── main_window.py           # Main window
│   │   ├── timeline_widget.py       # Timeline component
│   │   ├── monitor_widget.py        # Preview monitor
│   │   ├── mixer_panel.py           # Audio mixer
│   │   └── properties_panel.py      # Properties editor
│   ├── gstreamer/
│   │   ├── gst_pipeline.py          # GStreamer pipeline builder
│   │   ├── gst_player.py            # Playback engine
│   │   └── gst_renderer.py          # Export/render engine
│   ├── ffmpeg/
│   │   ├── ffmpeg_wrapper.py        # FFmpeg utilities
│   │   └── audio_processor.py       # Audio processing
│   └── main.py                      # Entry point
├── tests/
│   ├── test_timeline.py
│   ├── test_audio_engine.py
│   └── test_gstreamer_pipeline.py
├── assets/
│   ├── icons/
│   ├── styles/
│   └── sample_media/
├── docs/
│   ├── architecture.md
│   ├── api.md
│   └── user_guide.md
├── requirements.txt
├── setup.py
└── README.md
```

## 🚀 Quick Start

### Prerequisites
```bash
# Ubuntu/Debian
sudo apt-get install python3-dev python3-pip
sudo apt-get install libgstreamer1.0-0 libgstreamer-plugins-base1.0-0
sudo apt-get install gstreamer1.0-plugins-good gstreamer1.0-plugins-bad gstreamer1.0-plugins-ugly
sudo apt-get install ffmpeg libavcodec-extra
sudo apt-get install python3-pyqt6 libqt6gui6

# macOS
brew install gstreamer ffmpeg python@3.11
brew install qt6

# Windows
# Download GStreamer runtime, FFmpeg, and Python installer from official websites
```

### Installation

```bash
git clone https://github.com/gcibodas-pixel/video-editor-gstreamer.git
cd video-editor-gstreamer

python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

pip install -r requirements.txt
python src/main.py
```

## 📖 Dokumentasi

- [Architecture & Design](docs/architecture.md)
- [API Reference](docs/api.md)
- [User Guide](docs/user_guide.md)
- [Developer Guide](docs/developer_guide.md)
- [GStreamer Pipeline Documentation](docs/gstreamer_pipeline.md)

## 🎯 Development Roadmap

### Phase 1 (MVP) - Weeks 1-4
- [x] Project setup dan dependencies
- [ ] Core timeline data structure
- [ ] Video looping engine
- [ ] Multi-audio mixing
- [ ] Basic UI framework
- [ ] Live preview dengan GStreamer

### Phase 2 - Weeks 5-8
- [ ] Advanced timeline features (snapping, grouping)
- [ ] Audio waveform visualization
- [ ] Keyframe animation system
- [ ] Effects (fade, transitions)
- [ ] Export engine

### Phase 3 - Weeks 9-12
- [ ] Audio visualization (spectrum, levels)
- [ ] Color correction tools
- [ ] Time stretching & pitch correction
- [ ] Undo/redo system
- [ ] Performance optimization

### Phase 4+ - Polish & Optimization
- [ ] GPU acceleration
- [ ] Proxy editing (low-res for performance)
- [ ] Plugin system
- [ ] Advanced audio tools (EQ, compression)

## 🎬 Contoh Use Cases

### Use Case 1: Looping Video dengan Multiple Audio
```
Video: 30 detik (loop 4x = 2 menit total)
Audio Track 1: Background music (2 menit)
Audio Track 2: Narasi (1.5 menit, starts at 0s)
Audio Track 3: SFX (20 detik, starts at 1 menit)
Result: Video 2 menit dengan 3 audio tracks terintegrasi
```

### Use Case 2: Sync Audio dengan Video Loop
```
Total Audio Duration: 3 menit 30 detik
Video Duration: 30 detik
Sistem akan auto-loop video 7x untuk match audio
Volume automation di setiap track
Export ke MP4 dengan bitrate optimal
```

## 📝 License

MIT License - Lihat file LICENSE untuk detail

## 👥 Contributing

Kontribusi welcome! Silakan buat pull request atau buka issue untuk suggestions.

## 📧 Contact

Questions? Hubungi: gcibodas-pixel@github.com

---

**Status**: Early Development 🚧
**Last Updated**: 2026-07-24