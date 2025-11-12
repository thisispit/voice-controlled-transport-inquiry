# Delhi Bus Routes Application

A comprehensive application for finding and managing bus routes in Delhi with an intuitive UI and voice recognition capabilities.

## Features

- **Modern, Minimal UI**: Clean design with proper spacing and layout
- **Enhanced Voice Input**: Speak your query with natural language
  - Intelligent location matching with fuzzy approximation
  - Visual microphone feedback with animated sound waves
  - Multiple recognition alternatives for improved accuracy
  - Confidence score indication
- **Bus Route Search**: Find routes between any two locations
  - Auto-suggestions for location names
  - Estimated departure times and ETAs for each stop
  - Sort routes by time, distance, or fare
- **Admin Panel**: Manage bus routes and stoppages
  - Password protected (default: admin123)
  - Add, edit, and delete routes and stops
  - Search functionality

## Voice Input Features

The application supports advanced voice recognition capabilities:

- Natural language processing for queries like:
  - "from Connaught Place to Nehru Place"
  - "Dwarka to Janakpuri"
  - "Route from Saket to AIIMS"
- Automatic correction of location names
- Real-time visual feedback during listening
- Multiple recognition patterns for various phrase styles
- Fallback recognition when the primary service fails

## Installation

1. Make sure you have Python 3.7+ installed
2. Install required packages:
   ```
   pip install -r requirements.txt
   ```
3. For voice recognition features, you may need additional system dependencies:
   - On Windows: Run `install_voice_deps.bat`
   - On Linux: `sudo apt-get install python3-pyaudio portaudio19-dev`

## Usage

Run the application:
```
python run.py
```

For direct access to the admin panel:
```
python run.py --admin
```

## Admin Access

To access the admin panel from the main application:
1. Click "Admin Panel" in the top-right corner
2. Enter the password (default: admin123)

## License

This project is released under the MIT License. 