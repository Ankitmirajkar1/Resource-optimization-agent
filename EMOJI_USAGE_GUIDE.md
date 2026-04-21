# Emoji Usage Guide for Developers

## Quick Reference

When adding new emoji to the application, **always use the `EMOJI` dictionary** from `utils.py`:

```python
from utils import EMOJI

# ✅ DO THIS:
print(f"{EMOJI['check']} Task completed")
print(f"{EMOJI['error']} An error occurred")
CLIPrompt.print_success("Operation successful")

# ❌ DON'T DO THIS:
print("✅ Task completed")
print("❌ An error occurred")
```

## Available Emoji Keys

| Key | Emoji | ASCII | Use Case |
|-----|-------|-------|----------|
| `check` | ✅ | [OK] | Success, completion |
| `error` | ❌ | [X] | Errors, failures |
| `warning` | ⚠️ | [!] | Warnings, cautions |
| `info` | ℹ️ | [i] | Information, notes |
| `success` | ✅ | [OK] | Success messages |
| `arrow_down` | ↓ | v | Downsizing, decrease |
| `cost` | 💰 | $ | Cost, savings |
| `perf` | ⚡ | * | Performance, speed |
| `skip` | ⏭️ | >> | Skip, next |
| `header` | ✨ | >> | Section headers |

## How It Works

The system automatically detects platform capabilities:

```python
# In utils.py:
UNICODE_SUPPORT = _supports_unicode()  # True on modern terminals, False on Windows cmd.exe

EMOJI = {
    'check': '✅' if UNICODE_SUPPORT else '[OK]',
    'error': '❌' if UNICODE_SUPPORT else '[X]',
    # ... etc
}
```

**No configuration needed!** The right emoji/ASCII is selected automatically at startup.

## CLI Helpers

For consistency, use the helper methods in `CLIPrompt`:

```python
from utils import CLIPrompt

# Print messages
CLIPrompt.print_header("Resource Analysis")
CLIPrompt.print_success("Scan completed")
CLIPrompt.print_warning("High resource usage detected")
CLIPrompt.print_error("Authentication failed")
CLIPrompt.print_info("Using default scan window")
```

## Adding New Emoji

To add a new emoji to the system:

1. Add to `EMOJI` dictionary in `utils.py`:
   ```python
   EMOJI = {
       # ... existing entries ...
       'new_key': '🆕' if UNICODE_SUPPORT else '[NEW]',
   }
   ```

2. Use in code:
   ```python
   print(f"{EMOJI['new_key']} New feature activated")
   ```

## Cross-Platform Testing

### Test on Windows cmd.exe
```powershell
python main.py --scan
# Should show ASCII symbols like [OK], [X], [!]
```

### Test on Windows Terminal (Modern)
```powershell
python main.py --scan
# Should show emoji like ✅, ❌, ⚠️
```

### Test on Linux/macOS
```bash
python main.py --scan
# Should show emoji like ✅, ❌, ⚠️
```

## Troubleshooting

### I see [OK] instead of ✅
This is expected on Windows cmd.exe. The system is working correctly!

### I see garbled characters
Check your terminal encoding:
- Windows Terminal: Should be UTF-8 (default in modern versions)
- Legacy cmd.exe: Will use ASCII fallbacks (as designed)

### I see UnicodeEncodeError
This should not happen with the current implementation. If you do:
1. Check `UNICODE_SUPPORT` value at startup
2. Verify you're using `EMOJI['key']` and not hardcoded emoji
3. Ensure you're using `CLIPrompt` helper methods

---

**Last Updated:** Phase 1 - Unicode Fix Complete
