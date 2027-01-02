# Week 4: Error Handling, File I/O & JSON

- Specific exceptions: catch ValueError or FileNotFoundError instead of bare except:
- raise & HTTPException: return clear status codes and error messages (e.g., 401 on invalid token)
- Context managers: with open(path, encoding="utf-8") closes files automatically even on errors
- JSON serialization: json.dumps() converts dicts to strings; json.loads() parses strings back to dicts
- pathlib.Path: Path("static") / "index.html" works safely across Windows and Linux
