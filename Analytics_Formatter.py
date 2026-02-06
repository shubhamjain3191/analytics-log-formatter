import json
import pandas as pd
import re
import argparse
import os
import glob
import subprocess
import platform
import time
import sys
from datetime import datetime

"""
Analytics Log Formatter
=======================
Developer: Shubham Jain
GitHub: github.com/shubhamjain3191/analytics-log-formatter
Description: ETL tool to convert JSON log data to Excel format with filtering and monitoring capabilities
Version: 1.0
"""

def display_build_info():
    """
    Display build information at the top of the console
    """
    print("=" * 80)
    print("ANALYTICS LOG FORMATTER")
    print("=" * 80)
    print("Developer: Shubham Jain")
    print("Version: 1.0")
    print("Features: Real-time monitoring with refresh capability")
    print("Description: Converts JSON log data to Excel format with filtering")
    print("=" * 80)
    print()

def convert_timestamp_to_readable(timestamp_str):
    """
    Convert timestamp from log format to readable date-time format
    Input: [2025-07-17_19-25-35 +0530]
    Output: 2025-07-17 19:25:35 +05:30
    """
    if not timestamp_str:
        return ""
    
    try:
        # Remove brackets and extract the timestamp
        timestamp_str = timestamp_str.strip('[]')
        
        # Parse the timestamp
        # Format: 2025-07-17_19-25-35 +0530
        dt_str = timestamp_str.split(' ')[0]  # 2025-07-17_19-25-35
        timezone_str = timestamp_str.split(' ')[1]  # +0530
        
        # Convert underscore to space for datetime parsing
        dt_str = dt_str.replace('_', ' ')
        
        # Parse the datetime
        dt = datetime.strptime(dt_str, '%Y-%m-%d %H-%M-%S')
        
        # Format timezone (convert +0530 to +05:30)
        if len(timezone_str) == 5:  # +0530 format
            timezone_formatted = f"{timezone_str[:3]}:{timezone_str[3:]}"
        else:
            timezone_formatted = timezone_str
        
        # Return formatted datetime
        return dt.strftime('%Y-%m-%d %H:%M:%S') + ' ' + timezone_formatted
        
    except Exception as e:
        # If parsing fails, return original timestamp
        print(f"Warning: Could not parse timestamp '{timestamp_str}': {e}")
        return timestamp_str

def get_latest_log_file(log_directory):
    """
    Find the latest log file in the specified directory
    """
    # Check if directory exists
    if not os.path.exists(log_directory):
        print(f"Warning: Directory {log_directory} does not exist!")
        return None
    
    # Look for log files (common extensions)
    log_patterns = [
        os.path.join(log_directory, "*.log"),
        os.path.join(log_directory, "*.txt"),
        os.path.join(log_directory, "*log*"),
        os.path.join(log_directory, "*Log*")
    ]
    
    all_log_files = []
    for pattern in log_patterns:
        all_log_files.extend(glob.glob(pattern))
    
    if not all_log_files:
        print(f"No log files found in {log_directory}")
        return None
    
    # Get the latest file based on modification time
    latest_file = max(all_log_files, key=os.path.getmtime)
    
    print(f"Found {len(all_log_files)} log files in {log_directory}")
    print(f"Latest log file: {os.path.basename(latest_file)}")
    print(f"Last modified: {datetime.fromtimestamp(os.path.getmtime(latest_file))}")
    
    return latest_file

def get_log_file_info(file_path):
    """
    Get file modification time and size for change detection
    """
    if not file_path or not os.path.exists(file_path):
        return None, 0
    
    stat = os.stat(file_path)
    return stat.st_mtime, stat.st_size

def has_log_file_changed(file_path, last_modified_time, last_file_size):
    """
    Check if the log file has been modified since last check
    """
    if not file_path or not os.path.exists(file_path):
        return False
    
    try:
        current_mtime, current_size = get_log_file_info(file_path)
        
        # Check if either modification time or file size has changed
        time_changed = current_mtime > last_modified_time if last_modified_time else True
        size_changed = current_size != last_file_size
        
        if time_changed or size_changed:
            print(f"📊 File change detected:")
            print(f"   - Time changed: {time_changed} (current: {current_mtime}, last: {last_modified_time})")
            print(f"   - Size changed: {size_changed} (current: {current_size}, last: {last_file_size})")
            return True
        
        return False
        
    except Exception as e:
        print(f"⚠️  Error checking file changes: {e}")
        # If we can't check, assume it might have changed
        return True

def parse_text_file(file_path):
    """
    Parse text file containing multiple JSON objects with timestamps
    """
    data_entries = []
    
    with open(file_path, 'r', encoding='utf-8') as file:
        content = file.read()
    
    # Split content by timestamp pattern
    # Pattern: [YYYY-MM-DD_HH-MM-SS +HHMM]
    timestamp_pattern = r'\[\d{4}-\d{2}-\d{2}_\d{2}-\d{2}-\d{2} \+\d{4}\]'
    
    # Split by timestamp and process each section
    sections = re.split(timestamp_pattern, content)
    timestamps = re.findall(timestamp_pattern, content)
    
    # Process each section
    for i, section in enumerate(sections):
        if not section.strip():
            continue
            
        # Extract timestamp if available
        timestamp = timestamps[i-1] if i > 0 and i-1 < len(timestamps) else ""
        
        # Look for JSON objects in the section
        # Handle both "Common Data:" prefix and direct JSON objects
        lines = section.strip().split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Check if line contains "Common Data:" prefix
            if line.startswith('Common Data:'):
                json_str = line.replace('Common Data:', '').strip()
                try:
                    json_data = json.loads(json_str)
                    # Add timestamp to the data
                    json_data['timestamp'] = timestamp
                    data_entries.append(json_data)
                except json.JSONDecodeError:
                    print(f"Warning: Could not parse JSON in line: {line}")
        
        # Handle multi-line JSON objects
        # Look for sections that start with { and end with }
        section_text = section.strip()
        if section_text.startswith('{'):
            # Find the complete JSON object
            brace_count = 0
            json_start = 0
            json_end = 0
            
            for j, char in enumerate(section_text):
                if char == '{':
                    if brace_count == 0:
                        json_start = j
                    brace_count += 1
                elif char == '}':
                    brace_count -= 1
                    if brace_count == 0:
                        json_end = j + 1
                        break
            
            if json_start < json_end:
                json_str = section_text[json_start:json_end]
                try:
                    json_data = json.loads(json_str)
                    # Add timestamp to the data
                    json_data['timestamp'] = timestamp
                    data_entries.append(json_data)
                except json.JSONDecodeError:
                    print(f"Warning: Could not parse multi-line JSON in section")
    
    return data_entries

def get_workflow_filters_from_user():
    """
    Get workflow filters from user input at runtime
    """
    print("\nCategory Filter (event.workflow) Options:")
    print("1. Enter specific category values (comma-separated)")
    print("2. Press Enter without any input to process ALL category values")
    print("3. Type 'list' to see available category values first")
    print("Note: Category filter is case-insensitive")
    
    while True:
        user_input = input("\nEnter category filters (or press Enter for all): ").strip()
        
        if user_input.lower() == 'list':
            return 'list'
        elif user_input == '':
            return []  # Empty list means process all
        else:
            # Split by comma and clean up each value
            filters = [filter.strip() for filter in user_input.split(',') if filter.strip()]
            if filters:
                return filters
            else:
                print("Invalid input. Please enter category values separated by commas, or press Enter for all.")

def get_available_workflows(data_entries):
    """
    Get all available workflow values from the data
    """
    available_workflows = set()
    for entry in data_entries:
        if 'event.workflow' in entry:
            available_workflows.add(entry['event.workflow'])
    return sorted(available_workflows)

def filter_and_transform_data(data_entries, workflow_filters):
    """
    Filter data based on event.workflow values and transform to required format
    If workflow_filters is empty, return all entries
    """
    filtered_data = []
    
    # Convert filters to lowercase for case-insensitive comparison
    workflow_filters_lower = [filter.lower() for filter in workflow_filters] if workflow_filters else []
    
    for entry in data_entries:
        # If no filters provided, include all entries with event.workflow
        if not workflow_filters:
            if 'event.workflow' in entry:
                # Extract required fields
                sequence = entry.get('event.context_sequence', '')
                category = entry.get('event.workflow', '')
                subcategory = entry.get('event.subcategory', '')
                feature_name = entry.get('event.type', '')
                timestamp = entry.get('timestamp', '')
                
                # Convert timestamp to readable format
                readable_timestamp = convert_timestamp_to_readable(timestamp)
                
                # Only add if we have the required fields
                if category and subcategory and feature_name:
                    filtered_data.append({
                        'Sequence': sequence,
                        'Category': category,
                        'Sub-Category': subcategory,
                        'Feature Name': feature_name,
                        'Timestamp': readable_timestamp
                    })
        else:
            # Check if entry has event.workflow and it matches any of the filters (case-insensitive)
            if 'event.workflow' in entry and entry['event.workflow'].lower() in workflow_filters_lower:
                # Extract required fields
                sequence = entry.get('event.context_sequence', '')
                category = entry.get('event.workflow', '')
                subcategory = entry.get('event.subcategory', '')
                feature_name = entry.get('event.type', '')
                timestamp = entry.get('timestamp', '')
                
                # Convert timestamp to readable format
                readable_timestamp = convert_timestamp_to_readable(timestamp)
                
                # Only add if we have the required fields
                if category and subcategory and feature_name:
                    filtered_data.append({
                        'Sequence': sequence,
                        'Category': category,
                        'Sub-Category': subcategory,
                        'Feature Name': feature_name,
                        'Timestamp': readable_timestamp
                    })
    
    return filtered_data

def open_excel_file(file_path):
    """
    Open the Excel file with the default system application
    """
    try:
        if platform.system() == 'Windows':
            # Use 'start' command on Windows
            subprocess.run(['start', file_path], shell=True, check=True)
            print(f"Opening Excel file: {os.path.basename(file_path)}")
        elif platform.system() == 'Darwin':  # macOS
            # Use 'open' command on macOS
            subprocess.run(['open', file_path], check=True)
            print(f"Opening Excel file: {os.path.basename(file_path)}")
        else:  # Linux
            # Use 'xdg-open' command on Linux
            subprocess.run(['xdg-open', file_path], check=True)
            print(f"Opening Excel file: {os.path.basename(file_path)}")
    except subprocess.CalledProcessError as e:
        print(f"Warning: Could not automatically open Excel file: {e}")
        print(f"Please open the file manually: {file_path}")
    except Exception as e:
        print(f"Warning: Could not automatically open Excel file: {e}")
        print(f"Please open the file manually: {file_path}")

def export_to_excel(data, output_file):
    """
    Export filtered data to Excel file
    """
    if not data:
        print("No data to export!")
        return
    
    # Create DataFrame
    df = pd.DataFrame(data)
    
    try:
        # Try to export to Excel
        df.to_excel(output_file, index=False, sheet_name='Filtered Data')
        print(f"Data exported successfully to {output_file}")
        print(f"Total records exported: {len(data)}")
        
        # Automatically open the Excel file
        open_excel_file(output_file)
        
    except PermissionError:
        # File is locked (probably open in Excel)
        print(f"⚠️  Warning: Cannot update {output_file} - file is currently open in Excel")
        print("Creating a new file with updated data...")
        
        # Create a new file with a different name
        base_name = os.path.splitext(output_file)[0]
        extension = os.path.splitext(output_file)[1]
        counter = 1
        
        while True:
            new_output_file = f"{base_name}_updated_{counter}{extension}"
            try:
                df.to_excel(new_output_file, index=False, sheet_name='Filtered Data')
                print(f"✅ Data exported to new file: {new_output_file}")
                print(f"Total records exported: {len(data)}")
                
                # Open the new file
                open_excel_file(new_output_file)
                break
                
            except PermissionError:
                counter += 1
                if counter > 10:  # Prevent infinite loop
                    print("❌ Error: Could not create new file after multiple attempts")
                    return
                    
    except Exception as e:
        print(f"❌ Error exporting to Excel: {e}")

def update_existing_excel(data, output_file):
    """
    Try to update existing Excel file, close/delete/recreate if locked
    Returns the actual file path used
    """
    if not data:
        print("No data to export!")
        return output_file
    
    # Create DataFrame
    df = pd.DataFrame(data)
    
    try:
        # Try to update the existing file
        df.to_excel(output_file, index=False, sheet_name='Filtered Data')
        print(f"✅ Updated existing file: {output_file}")
        print(f"Total records exported: {len(data)}")
        # Open the file after updating
        open_excel_file(output_file)
        return output_file
        
    except PermissionError:
        # File is locked (probably open in Excel)
        print(f"⚠️  Warning: Cannot update {output_file} - file is currently open in Excel")
        print("Closing Excel file and creating fresh copy...")
        
        try:
            # Try to close only the specific file in Excel
            file_closed = close_specific_excel_file(output_file)
            
            # Wait a moment for file to be released
            time.sleep(2)
            
            # Try to delete the existing file
            if os.path.exists(output_file):
                try:
                    os.remove(output_file)
                    print(f"✅ Deleted existing file: {output_file}")
                except PermissionError:
                    print(f"⚠️  Could not delete {output_file} - file may still be in use")
                    if not file_closed:
                        print("Trying to force close Excel and retry...")
                        # Fallback: try to close Excel if file deletion fails
                        try:
                            subprocess.run(['taskkill', '/f', '/im', 'excel.exe'], 
                                         shell=True, capture_output=True, timeout=5)
                            print("✅ Closed Excel application (fallback)")
                            time.sleep(2)
                            # Try deletion again
                            if os.path.exists(output_file):
                                os.remove(output_file)
                                print(f"✅ Deleted existing file: {output_file}")
                        except:
                            print(f"❌ Could not delete file even after closing Excel")
                            # Fall back to creating new file with different name
                            return create_new_file_with_suffix(data, output_file)
            
            # Create new file with same name
            df.to_excel(output_file, index=False, sheet_name='Filtered Data')
            print(f"✅ Created fresh file: {output_file}")
            print(f"Total records exported: {len(data)}")
            
            # Open the new file
            open_excel_file(output_file)
            return output_file
            
        except Exception as e:
            print(f"⚠️  Error during file replacement: {e}")
            print("Falling back to creating new file with different name...")
            return create_new_file_with_suffix(data, output_file)
                    
    except Exception as e:
        print(f"❌ Error updating Excel file: {e}")
        return output_file

def create_new_file_with_suffix(data, output_file):
    """
    Create a new file with _updated suffix as fallback
    """
    base_name = os.path.splitext(output_file)[0]
    extension = os.path.splitext(output_file)[1]
    counter = 1
    
    while True:
        new_output_file = f"{base_name}_updated_{counter}{extension}"
        try:
            df = pd.DataFrame(data)
            df.to_excel(new_output_file, index=False, sheet_name='Filtered Data')
            print(f"✅ Created new file: {new_output_file}")
            print(f"Total records exported: {len(data)}")
            
            # Open the new file
            open_excel_file(new_output_file)
            return new_output_file
            
        except PermissionError:
            counter += 1
            if counter > 10:  # Prevent infinite loop
                print("❌ Error: Could not create new file after multiple attempts")
                return output_file

def close_specific_excel_file(file_path):
    """
    Try to close a specific Excel file without closing the entire Excel application
    """
    if not file_path or not os.path.exists(file_path):
        return False
    
    file_name = os.path.basename(file_path)
    
    try:
        # Method 1: Try to use Excel COM object to close specific file
        if platform.system() == 'Windows':
            try:
                import win32com.client
                excel = win32com.client.Dispatch("Excel.Application")
                for workbook in excel.Workbooks:
                    if workbook.Name == file_name:
                        workbook.Close(SaveChanges=False)
                        print(f"✅ Closed Excel file: {file_name}")
                        return True
                excel.Quit()
            except ImportError:
                print("⚠️  win32com not available, trying alternative method")
            except Exception as e:
                print(f"⚠️  Could not close via COM: {e}")
        
        # Method 2: Try to send Alt+F4 to the specific window
        try:
            import pygetwindow as gw
            windows = gw.getWindowsWithTitle(file_name)
            for window in windows:
                window.close()
                print(f"✅ Closed window: {file_name}")
                return True
        except ImportError:
            print("⚠️  pygetwindow not available")
        except Exception as e:
            print(f"⚠️  Could not close window: {e}")
        
        # Method 3: Try to use taskkill with window title filter
        try:
            result = subprocess.run(['tasklist', '/FI', f'WINDOWTITLE eq *{file_name}*'], 
                                  shell=True, capture_output=True, text=True, timeout=5)
            if file_name in result.stdout:
                # Found the process, try to close it gracefully
                subprocess.run(['taskkill', '/F', '/FI', f'WINDOWTITLE eq *{file_name}*'], 
                             shell=True, capture_output=True, timeout=5)
                print(f"✅ Closed process for file: {file_name}")
                return True
        except Exception as e:
            print(f"⚠️  Could not close process: {e}")
        
        return False
        
    except Exception as e:
        print(f"❌ Error closing file: {e}")
        return False

def process_log_file(input_file, workflow_filters, output_file):
    """
    Process a log file and export to Excel
    Returns the number of processed records and the actual file path used
    """
    try:
        # Parse the text file
        print("Parsing input file...")
        data_entries = parse_text_file(input_file)
        print(f"Found {len(data_entries)} JSON entries")
        
        # Filter and transform data
        print("Filtering and transforming data...")
        filtered_data = filter_and_transform_data(data_entries, workflow_filters)
        print(f"Filtered to {len(filtered_data)} entries")
        
        # Export to Excel - always create new file
        print("Exporting to Excel...")
        export_to_excel(filtered_data, output_file)
        
        # Display summary
        if filtered_data:
            print(f"\n✅ Successfully processed {len(filtered_data)} records")
        else:
            print("\nNo data found matching the specified category filters.")
            if workflow_filters:
                print("Available category values in the file:")
                available_workflows = get_available_workflows(data_entries)
                for workflow in available_workflows:
                    print(f"  - {workflow}")
            else:
                print("All category values were processed.")
        
        return len(filtered_data), output_file
        
    except FileNotFoundError:
        print(f"Error: Input file '{input_file}' not found!")
        return 0, output_file
    except Exception as e:
        print(f"Error: {str(e)}")
        return 0, output_file

def process_log_file_for_refresh(input_file, workflow_filters, output_file):
    """
    Process a log file and export to Excel for refresh operations
    Uses update_existing_excel to handle file locking
    Returns the number of processed records and the actual file path used
    """
    try:
        # Parse the text file
        print("Parsing input file...")
        data_entries = parse_text_file(input_file)
        print(f"Found {len(data_entries)} JSON entries")
        
        # Filter and transform data
        print("Filtering and transforming data...")
        filtered_data = filter_and_transform_data(data_entries, workflow_filters)
        print(f"Filtered to {len(filtered_data)} entries")
        
        # Export to Excel - handle file locking for refresh
        print("Exporting to Excel...")
        actual_file_path = update_existing_excel(filtered_data, output_file)
        
        # Display summary
        if filtered_data:
            print(f"\n✅ Successfully processed {len(filtered_data)} records")
        else:
            print("\nNo data found matching the specified category filters.")
            if workflow_filters:
                print("Available category values in the file:")
                available_workflows = get_available_workflows(data_entries)
                for workflow in available_workflows:
                    print(f"  - {workflow}")
            else:
                print("All category values were processed.")
        
        return len(filtered_data), actual_file_path
        
    except FileNotFoundError:
        print(f"Error: Input file '{input_file}' not found!")
        return 0, output_file
    except Exception as e:
        print(f"Error: {str(e)}")
        return 0, output_file

def show_refresh_menu():
    """
    Display the refresh menu options
    """
    print("\n" + "="*60)
    print("REAL-TIME MONITORING MENU")
    print("="*60)
    print("Options:")
    print("  R - Refresh Excel file with latest log data")
    print("  N - Create new Excel file with timestamp")
    print("  Q - Quit monitoring")
    print("  H - Show this help menu")
    print("="*60)

def monitor_and_refresh(input_file, workflow_filters, output_file):
    """
    Monitor log file for changes and allow user to refresh
    """
    print("\n🎯 Starting real-time monitoring mode...")
    print("The script will now monitor for log file changes.")
    print("You can refresh the Excel file anytime new data is available.")
    
    # Get initial file info
    last_modified_time, last_file_size = get_log_file_info(input_file)
    current_output_file = output_file
    
    show_refresh_menu()
    
    while True:
        try:
            # Check if log file has changed
            if has_log_file_changed(input_file, last_modified_time, last_file_size):
                print(f"\n📝 Log file has been updated: {os.path.basename(input_file)}")
                print("Press 'R' to refresh with new data, or 'N' to create new file.")
            
            # Get user input with timeout
            print("\nEnter command (R/N/Q/H): ", end='', flush=True)
            
            # Use a simple input method for Windows
            try:
                user_input = input().strip().upper()
            except KeyboardInterrupt:
                print("\n\nExiting monitoring mode...")
                break
            
            if user_input == 'R':
                print("\n🔄 Refreshing Excel file (close & recreate)...")
                
                # Check if log file has actually changed
                current_mtime, current_size = get_log_file_info(input_file)
                if not has_log_file_changed(input_file, last_modified_time, last_file_size):
                    print("⚠️  No new data in log file. Skipping refresh.")
                    continue
                
                # Update file info AFTER confirming there are changes
                last_modified_time, last_file_size = current_mtime, current_size
                
                # Close Excel and recreate the same file
                try:
                    # Try to close only the specific file in Excel
                    file_closed = close_specific_excel_file(current_output_file)
                    
                    # Wait for file to be released
                    time.sleep(2)
                    
                    # Try to delete the existing file
                    if os.path.exists(current_output_file):
                        try:
                            os.remove(current_output_file)
                            print(f"✅ Deleted existing file: {current_output_file}")
                        except PermissionError:
                            print(f"⚠️  Could not delete {current_output_file} - file may still be in use")
                            if not file_closed:
                                print("Trying to force close Excel and retry...")
                                # Fallback: try to close Excel if file deletion fails
                                try:
                                    subprocess.run(['taskkill', '/f', '/im', 'excel.exe'], 
                                                 shell=True, capture_output=True, timeout=5)
                                    print("✅ Closed Excel application (fallback)")
                                    time.sleep(2)
                                    # Try deletion again
                                    if os.path.exists(current_output_file):
                                        os.remove(current_output_file)
                                        print(f"✅ Deleted existing file: {current_output_file}")
                                except:
                                    print(f"❌ Could not delete file even after closing Excel")
                                    continue
                    
                    # Process and create fresh file with same name
                    records_processed, actual_file_path = process_log_file_for_refresh(input_file, workflow_filters, current_output_file)
                    if records_processed > 0:
                        print(f"✅ Refreshed with {records_processed} records")
                        current_output_file = actual_file_path
                        # Explicitly open the file after refresh
                        open_excel_file(current_output_file)
                    else:
                        print("⚠️  No new data to refresh")
                        
                except Exception as e:
                    print(f"❌ Error during refresh: {e}")
                    print("Falling back to creating new file...")
                    # Fallback to creating new file
                    new_output_file = f'output_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
                    records_processed, actual_file_path = process_log_file_for_refresh(input_file, workflow_filters, new_output_file)
                    if records_processed > 0:
                        current_output_file = actual_file_path
                        # Explicitly open the file after fallback
                        open_excel_file(current_output_file)
                    
            elif user_input == 'N':
                print("\n📄 Creating new Excel file (keep existing open)...")
                
                # Check if log file has actually changed
                current_mtime, current_size = get_log_file_info(input_file)
                if not has_log_file_changed(input_file, last_modified_time, last_file_size):
                    print("⚠️  No new data in log file. Skipping new file creation.")
                    continue
                
                # Update file info AFTER confirming there are changes
                last_modified_time, last_file_size = current_mtime, current_size
                
                # Create new file with timestamp - don't close existing
                new_output_file = f'output_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
                # Process and create new file
                records_processed, actual_file_path = process_log_file_for_refresh(input_file, workflow_filters, new_output_file)
                if records_processed > 0:
                    print(f"✅ Created new file with {records_processed} records: {actual_file_path}")
                    current_output_file = actual_file_path
                    # Explicitly open the file after creating new file
                    open_excel_file(current_output_file)
                else:
                    print("⚠️  No data to export")
                    
            elif user_input == 'Q':
                print("\n👋 Exiting monitoring mode...")
                break
                
            elif user_input == 'H':
                show_refresh_menu()
                
            else:
                print("❌ Invalid command. Press 'H' for help.")
                
        except KeyboardInterrupt:
            print("\n\n👋 Exiting monitoring mode...")
            break
        except Exception as e:
            print(f"❌ Error in monitoring: {e}")
            break

def main():
    # Display build information at startup
    display_build_info()
    
    # Automatically detect the AppData path from system environment
    appdata_local = os.getenv('LOCALAPPDATA')
    if not appdata_local:
        # Fallback to USERPROFILE if LOCALAPPDATA is not available
        user_profile = os.getenv('USERPROFILE')
        if user_profile:
            appdata_local = os.path.join(user_profile, 'AppData', 'Local')
        else:
            print("Error: Could not detect AppData path from system environment!")
            pause_before_exit()
            return
    
    # Define the log directory path using detected AppData
    # CONFIGURE THIS PATH for your specific application
    log_directory = os.path.join(appdata_local, 'Temp', 'app_sandbox', 'AppAnalyticsLogs')
    
    print(f"Looking for log files in: {log_directory}")
    
    # Get the latest log file automatically
    input_file = get_latest_log_file(log_directory)
    
    # Fallback to local file if automatic detection fails
    if input_file is None:
        print("Trying fallback to local input file...")
        local_files = ['input.log', 'sample_input.log', 'sample_input.txt']
        for local_file in local_files:
            if os.path.exists(local_file):
                input_file = local_file
                print(f"Using local file: {input_file}")
                break
        
        if input_file is None:
            print("Error: Could not find any log files!")
            print("Please check if the directory exists and contains log files, or place a log file in the script directory.")
            pause_before_exit()
            return
    
    # Always create a new output file with timestamp
    output_file = f'output_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
    
    print("Analytics Log Formatter - JSON to Excel Converter")
    print("=" * 50)
    print(f"Input file: {input_file}")
    print(f"Output file: {output_file}")
    print("=" * 50)
    
    try:
        # Parse the text file
        print("Parsing input file...")
        data_entries = parse_text_file(input_file)
        print(f"Found {len(data_entries)} JSON entries")
        
        # Get workflow filters from user
        workflow_filters = get_workflow_filters_from_user()
        
        # Handle 'list' command
        if workflow_filters == 'list':
            print("\nAvailable category values in the file:")
            available_workflows = get_available_workflows(data_entries)
            for workflow in available_workflows:
                print(f"  - {workflow}")
            
            # Ask again for filters after showing the list
            workflow_filters = get_workflow_filters_from_user()
            if workflow_filters == 'list':
                print("Exiting...")
                pause_before_exit()
                return
        
        # Display selected filters
        if workflow_filters:
            print(f"\nFiltering by category values: {workflow_filters}")
        else:
            print("\nProcessing ALL category values")
        
        # Initial processing - always create new file
        print("Creating new Excel file...")
        records_processed, actual_file_path = process_log_file(input_file, workflow_filters, output_file)
        
        if records_processed > 0:
            # Directly start real-time monitoring
            print("\n🎯 Starting real-time monitoring mode...")
            print("The script will now monitor for log file changes.")
            print("You can refresh the Excel file anytime new data is available.")
            
            # Start real-time monitoring
            monitor_and_refresh(input_file, workflow_filters, actual_file_path)
        else:
            print("\nNo data was processed. Exiting...")
            pause_before_exit()
        
    except FileNotFoundError:
        print(f"Error: Input file '{input_file}' not found!")
        print("Please make sure the input file exists in the specified directory.")
        pause_before_exit()
    except Exception as e:
        import traceback
        print(f"\nError: {str(e)}")
        print("\nFull error details:")
        traceback.print_exc()
        pause_before_exit()

def pause_before_exit():
    """Pause before exiting - works even if there's an error"""
    try:
        # Always try to pause, even if not in a terminal
        print("\nPress Enter to exit...", flush=True)
        input()
    except:
        # If input fails, wait anyway so user can see the error
        print("\nWaiting 10 seconds before closing...", flush=True)
        time.sleep(10)

if __name__ == "__main__":
    # Print immediately to verify script is running
    print("Starting Analytics Log Formatter...", flush=True)
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nProgram interrupted by user.")
        pause_before_exit()
    except SystemExit:
        # Don't catch system exits
        raise
    except Exception as e:
        import traceback
        print("\n" + "="*80)
        print("FATAL ERROR OCCURRED")
        print("="*80)
        print(f"Error: {str(e)}")
        print("\nFull error details:")
        print("-"*80)
        traceback.print_exc()
        print("="*80)
        pause_before_exit()
        sys.exit(1)
