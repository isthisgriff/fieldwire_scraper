# Fieldwire Image Scraper

A Python script using Playwright to download all images from your Fieldwire account while preserving project organization and metadata.

## Features

- ✅ Downloads all images from all projects and tasks
- ✅ Preserves folder organization (Project → Task → Images)
- ✅ Captures metadata (upload dates, uploader names, descriptions)
- ✅ Resume capability (can continue if interrupted)
- ✅ Progress tracking and error logging
- ✅ Handles thousands of images reliably

## Setup

### 1. Install Python
Make sure you have Python 3.8+ installed. Check with:
```bash
python --version
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Install Playwright Browsers
After installing the package, install the browser:
```bash
playwright install chromium
```

## Usage

### Basic Usage
Run the script:
```bash
python fieldwire_scraper.py
```

You'll be prompted for:
- Your Fieldwire email
- Your Fieldwire password
- Download directory (optional, defaults to `./downloads`)

### What Happens

The script will:
1. Log in to your Fieldwire account
2. Navigate through all projects
3. For each project, visit all tasks
4. Download all images from each task's activity section
5. Save images with this structure:
   ```
   downloads/
   ├── Project_Name/
   │   ├── Task_Name/
   │   │   ├── metadata.json
   │   │   ├── 0001_image.jpg
   │   │   ├── 0002_image.jpg
   │   │   └── ...
   │   └── Another_Task/
   │       └── ...
   └── Another_Project/
       └── ...
   ```

### Resume Functionality

If the script is interrupted:
- Progress is saved in `downloads/download_progress.csv`
- Simply run the script again with the same download directory
- It will automatically skip already-completed tasks

### Logs

- **Progress**: `downloads/download_progress.csv` - tracks completed tasks
- **Errors**: `downloads/error_log.txt` - logs any errors encountered

## Customization

### Important Selectors to Adjust

The script includes CSS selectors that may need adjustment based on Fieldwire's actual HTML structure. Look for comments marked with "adjust selector as needed":

1. **Login selectors** (lines ~50-60)
2. **Project list selectors** (line ~85)
3. **Task list selectors** (lines ~115-120)
4. **Image containers** (line ~165)
5. **Download button** (line ~180)

### Running in Headless Mode

By default, the browser window is visible. To run in the background:

Edit line ~260 in `fieldwire_scraper.py`:
```python
browser = await p.chromium.launch(
    headless=True,  # Change False to True
    downloads_path=str(self.download_dir / 'temp_downloads')
)
```

### Adjusting Delays

If the script is running too fast and missing elements, increase the delays:
- Line ~120: `await asyncio.sleep(1)` - after clicking Tasks tab
- Line ~185: `await asyncio.sleep(0.5)` - after hovering over image
- Line ~230: `await asyncio.sleep(0.5)` - between image downloads

## Troubleshooting

### Login Issues
- Check your credentials
- Ensure you don't have 2FA enabled (or handle it manually in the browser window)
- The script may need selector adjustments for your Fieldwire login page

### Images Not Downloading
1. Open the browser window (set `headless=False`)
2. Watch where the script navigates
3. Check the console output for errors
4. Adjust selectors in the code based on what you see

### Selector Debugging
If elements aren't being found:
1. Run with `headless=False`
2. When the browser opens, right-click elements and "Inspect"
3. Find the actual class names and IDs
4. Update selectors in the script

### Metadata Not Captured
The `_extract_image_metadata` function tries to find common patterns. If it's not working:
1. Inspect the HTML around images in the Activity section
2. Update the selectors in lines ~245-260

## Performance Notes

- **Speed**: With delays, expect ~2-5 seconds per image
- **Thousands of images**: May take several hours
- **Memory**: Minimal - downloads are streamed to disk
- **Resume**: Safe to interrupt and restart

## Known Limitations

- Requires valid Fieldwire credentials
- Cannot download if account features are fully disabled
- Selectors may need adjustment if Fieldwire updates their UI
- Does not handle 2FA automatically

## Tips

1. **Test first**: Run on a small project to verify selectors work
2. **Monitor initially**: Watch the first few downloads with `headless=False`
3. **Check metadata**: Review `metadata.json` files to ensure data is captured
4. **Batch processing**: The script processes all projects - you can't easily select specific ones without code modification

## Need Help?

If you encounter issues:
1. Check the `error_log.txt` file
2. Run with `headless=False` to see what's happening
3. Verify selectors match Fieldwire's current HTML structure
4. Add `print()` statements for debugging

## Security Note

- Your password is only used for login and is not stored
- Consider using environment variables for credentials in production:
  ```python
  import os
  email = os.getenv('FIELDWIRE_EMAIL')
  password = os.getenv('FIELDWIRE_PASSWORD')
  ```
