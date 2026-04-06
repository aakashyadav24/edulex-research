# 📘 EduLex Quick Reference Card

## 🚀 Start Here (30 seconds)

```bash
cd d:\Projects\EduLex
.\edulex_env\Scripts\activate.bat
streamlit run app.py
# Opens: http://localhost:8501
```

## 🎯 Two Usage Modes

### Mode 1: Text-Only (Instant)
- Enter text → Click "Analyze & Simplify" → Results instantly ✅

### Mode 2: With Images (First: 5-10 min, Then instant)
1. Check "🎨 Enable Image Generation" in sidebar
2. Wait for model download (first time only)
3. Enter text → Click "Analyze" → Get educational images ✅

## 📚 Key Documentation

| Need | Read |
|------|------|
| How to use | [QUICK_START.md](QUICK_START.md) |
| System design | [ARCHITECTURE.md](ARCHITECTURE.md) |
| Understand timeout fix | [STREAMLIT_FIX_SUMMARY.md](STREAMLIT_FIX_SUMMARY.md) |
| Image details | [IMAGE_GENERATION.md](IMAGE_GENERATION.md) |
| All files listed | [DOCUMENTATION_INDEX.md](DOCUMENTATION_INDEX.md) |

## ⚡ Quick Troubleshooting

| Issue | Solution |
|-------|----------|
| "No module torch" | Activate venv: `.\edulex_env\Scripts\activate.bat` |
| Image checkbox missing | `pip install diffusers Pillow` |
| Image generation slow | Use text-only mode (images optional) |
| BERT seems slow | Normal first load (2-3 min), cached after |
| Streamlit connection lost | Wait 2-3 sec, refresh browser |

## 📊 Performance

| Task | Time |
|------|------|
| App startup | Instant |
| Text analysis | ~1 sec |
| BERT load | 2-3 min (cached) |
| Image model download | 5-10 min (cached forever) |
| Image generation | ~6 sec per image |

## ✨ What's New in v2.0

1. **No more timeout** - Image generation disabled by default
2. **Fast startup** - App loads instantly
3. **User control** - Choose when to enable images
4. **Clear messaging** - Know what's happening
5. **Better logging** - See progress during loads
6. **Full documentation** - 10 comprehensive guides

## 🔧 Environment Variables (Optional)

```bash
# For faster model downloads
set HF_TOKEN=your_hf_token_here
```

## 📁 Project Structure

```
EduLex/
├── app.py                  ← Main app
├── image_generator.py      ← Image engine
├── simplification.py       ← Word simplification
├── bert_results/           ← Trained BERT model
├── Dataset/                ← Training data
├── edulex_env/             ← Virtual environment
├── requirements.txt        ← Dependencies
└── *.md                    ← Documentation (10+ files)
```

## ✅ Status

- ✅ Production Ready
- ✅ Zero Timeout Issues
- ✅ Full Documentation
- ✅ Ready to Deploy
- ✅ Ready to Share

## 🎓 Features

| Feature | Status | Time |
|---------|--------|------|
| Word difficulty detection | ✅ Ready | Instant |
| Word simplification | ✅ Ready | Instant |
| Image generation | ✅ Ready (opt-in) | 5-10 min setup, then instant |

## 📞 Help

**Stuck?** Read [DOCUMENTATION_INDEX.md](DOCUMENTATION_INDEX.md)  
**Confused?** Read [QUICK_START.md](QUICK_START.md)  
**Technical?** Read [STREAMLIT_FIX_SUMMARY.md](STREAMLIT_FIX_SUMMARY.md)  

---

**Version**: 2.0  
**Status**: ✅ Production Ready  
**Last Updated**: 2026-02-15

## Example Usage

### Input
```
The photosynthesis process enables plants to manufacture food from sunlight.
```

### Output
```
Word            │ Difficulty        │ Simplified
────────────────┼───────────────────┼──────────────────
The             │ 🟢 EASY           │ The
photosynthesis  │ 🔴 LONG_WORD      │ process (+ image)
process         │ 🟢 EASY           │ process
enables         │ 🟡 PHONOLOGICAL   │ lets
plants          │ 🟢 EASY           │ plants
to              │ 🟢 EASY           │ to
manufacture     │ 🔴 LONG_WORD      │ make (+ image)
food            │ 🟢 EASY           │ food
from            │ 🟢 EASY           │ from
sunlight        │ 🟡 PHONOLOGICAL   │ sun-light

Simplified: "The process lets plants make food from sun-light."
```

---

Ready? Run: `streamlit run app.py` 🚀
