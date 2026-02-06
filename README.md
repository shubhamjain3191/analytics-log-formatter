# Analytics Log Formatter

Developer: Shubham Jain

A Python tool that processes analytics event logs and converts JSON data to Excel. Useful for QA engineers and data analysts who need to test and analyze application event tracking.

## Key Features

- Converts JSON log data to Excel format
- Real-time monitoring of log files
- Filter events by workflow categories
- Works on Windows (can be adapted for other platforms)
- Can build standalone .exe files with PyInstaller
- Automatically opens Excel files after export

## Use Cases

This tool is useful for:
- QA Engineers: Testing and validating analytics events
- Data Analysts: Reviewing event data and creating reports
- Product Teams: Analyzing user interaction patterns
- Analytics Teams: Monitoring button clicks and feature usage

## Input Format

The script expects log files with the following format:

```
[2025-07-08_19-55-23 +0530] 
Common Data: {"event.build":"consumer","event.product_language":"en_US","source.name":"Desktop Application","source.version":"1.0.12345"}
[2025-07-08_19-55-23 +0530] 
{
    "content.id": "0",
    "event.category": "DESKTOP",
    "event.context_sequence": "1",
    "event.subcategory": "SessionGUID",
    "event.type": "d0275802-0675-4a49-8037-c9a032fd6cbd",
    "event.workflow": "Feature_Tracking"
}
```

## Installation

Clone the repository and install dependencies:

```bash
git clone https://github.com/shubhamjain3191/analytics-log-formatter.git
cd analytics-log-formatter
pip install -r requirements.txt
```

## Creating an Executable

To build a standalone executable that doesn't require Python:

Option 1 - Using the build script:
```bash
python build_exe.py
```

Option 2 - Using the batch file (Windows):
```bash
build.bat
```

Option 3 - Manual PyInstaller command:
```bash
pip install pyinstaller
pyinstaller --onefile --name=Analytics_Formatter --console Analytics_Formatter.py
```

The executable will be created at `dist/Analytics_Formatter.exe`. You can copy this to any Windows machine and run it without Python installed.

## Usage

Run the script:

```bash
python Analytics_Formatter.py
```

The script will:
1. Find the latest log file from the configured directory
2. Process the JSON objects
3. Ask for workflow filters interactively
4. Filter based on specified workflow values (or process all if none specified)
5. Export to Excel
6. Automatically open the Excel file
7. Start real-time monitoring mode

### Real-Time Monitoring

After the Excel file is created, the script starts monitoring mode. You'll see a menu with these options:

- R - Refresh Excel file (closes and recreates with latest data)
- N - Create new Excel file with timestamp (keeps existing file open)
- Q - Quit monitoring
- H - Show help menu

Use R to get an updated version of the same file, or N to create a new file for comparison.

### Workflow Filtering

When you run the script, you'll be prompted to enter workflow filters. You can:

- Enter specific values: `Feature_Tracking, User_Actions` (comma-separated)
- Press Enter: Process all workflows in the file
- Type 'list': See available workflow values first

The filter is case-insensitive, so you can enter values in any case.

### Log File Detection

The script looks for log files in this order:
1. `%LOCALAPPDATA%\Temp\app_sandbox\AppAnalyticsLogs` (primary location)
2. Local directory: `input.log`, `sample_input.log`, `sample_input.txt`

### Customizing the Script

To configure for your application, edit the `main()` function in `Analytics_Formatter.py` (around line 802):

```python
log_directory = os.path.join(appdata_local, 'Temp', 'your_app_name', 'LogDirectory')
```

You can also customize the output file naming, JSON field mappings, timestamp format, and Excel column names.

## Output

The Excel file contains these columns:
- Sequence: `event.context_sequence` value
- Category: `event.workflow` value
- Sub-Category: `event.subcategory` value
- Feature Name: `event.type` value
- Timestamp: Readable timestamp format

## Example Output

Based on the sample input, the Excel file will contain:

| Sequence | Category | Sub-Category | Feature Name | Timestamp |
|----------|----------|--------------|--------------|-----------|
| 1 | Feature_Tracking | Button_Clicked | HomeView | 2025-07-08 19:55:23 +05:30 |
| 2 | User_Actions | Dialog_Opened | HelpDialog | 2025-07-08 19:55:23 +05:30 |
| 3 | Analytics_Events | FeatureUsage | ExportPDF | 2025-07-08 19:56:15 +05:30 |

## System Requirements

- Windows (can be adapted for Linux/Mac)
- Python 3.6 or higher
- Log files in the expected JSON format

## Error Handling

The script handles errors for missing directories, no log files found, invalid JSON, missing fields, encoding issues, and Excel file locking problems.

## Troubleshooting

**No log files found:**
- Make sure your application has generated log files
- Check if the log directory exists
- Update the log directory path in the script
- Place a log file in the script directory as fallback

**No data exported:**
- Use the 'list' option to see available workflow values
- Enter the correct workflow values when prompted
- Check that your log files contain the expected JSON structure

**Monitoring issues:**
- Verify the log file path is correct
- Check if the log file is being written by your application
- Try creating a new file (option N) instead of refreshing (option R)
- Restart the script if monitoring becomes unresponsive

**Excel file locked:**
- The script will try to close Excel automatically
- Close Excel manually and retry if needed
- Use the 'N' command to create a new file instead

## Dependencies

Required packages:
- pandas>=1.3.0
- openpyxl>=3.0.0
- pyinstaller>=5.0.0

Uses built-in libraries: json, re, datetime, os, glob, subprocess, platform, time

## Configuration for Different Applications

To adapt this for your application:

1. Update the log directory path in `Analytics_Formatter.py` (around line 802)
2. Adjust JSON field names in the `filter_and_transform_data()` function if needed
3. Customize timestamp format in `parse_text_file()` (around line 169) and `convert_timestamp_to_readable()` (around line 39)

## Project Structure

```
analytics-log-formatter/
├── Analytics_Formatter.py   # Main script
├── README.md                 # This file
├── requirements.txt          # Python dependencies
├── build_exe.py             # Build script with optimizations
├── build_simple.py          # Simple build script
├── build_optimized.py       # Optimized build with compression
├── build.bat                # Windows batch build script
├── sample_input.log         # Sample log file
├── sample_input.txt         # Sample log file (alternate)
└── input.log                # Sample log file (fallback)
```

## License

MIT License - Feel free to use and modify for your needs.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Author

Shubham Jain

## Future Enhancements

Possible improvements:
- Support for additional output formats (CSV, JSON, database)
- Batch processing for multiple log files
- Configuration file support
- GUI interface option
- Cloud storage integration
