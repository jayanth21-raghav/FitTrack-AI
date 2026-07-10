# FitTrack AI - Smart Fitness Tracker & Diet Planner

A modern web application for tracking workouts, meals, and generating AI-powered diet plans.

## Features

- 🏃 **Workout Tracking**: Log and monitor your fitness activities
- 🍎 **Nutrition Tracking**: Track meals and macronutrients
- 🤖 **AI Diet Plans**: Generate personalized diet recommendations
- 📊 **Progress Dashboard**: Visual progress tracking and analytics
- 👤 **User Profiles**: Personal fitness goals and achievements

## Tech Stack

- **Backend**: FastAPI (Python)
- **Frontend**: HTML, CSS, JavaScript, Bootstrap
- **Database**: SQLite (via SQLAlchemy)
- **AI**: Integrated AI for diet plan generation

## Quick Start

### Option 1: Automated Scripts (Recommended)

#### Windows Batch Script
```bash
# Double-click the run_both.bat file in the project root
run_both.bat
```

#### PowerShell Script
```powershell
# Run the PowerShell script
.\run_both.ps1
```

### Option 2: Manual Terminal Commands

#### Terminal 1 - Start Backend Server
```bash
cd server
python main.py
```
Server will run on: http://localhost:8000

#### Terminal 2 - Start Frontend Client
```bash
cd client
python -m http.server 3000
```
Client will run on: http://localhost:3000

## Access the Application

Once both servers are running:
1. Open your browser
2. Navigate to: http://localhost:3000
3. The application will connect to the API at http://localhost:8000

## Admin Access

Use the built-in admin account to log in via the Admin Login tab on the frontend.
- Email: `jayanthp083@gmail.com`
- Password: `JayanthP0022`

## API Endpoints

- `GET /` - Health check
- `POST /api/auth/login` - User login
- `POST /api/auth/signup` - User registration
- `GET /api/workouts/weekly` - Get weekly workouts
- `POST /api/workouts/` - Log new workout
- `GET /api/meals/today` - Get today's meals
- `POST /api/meals/` - Log new meal
- `POST /api/ai/generate-diet-plan` - Generate AI diet plan

## Project Structure

```
MainProject/
├── server/                 # FastAPI backend
│   ├── main.py            # Application entry point
│   ├── app/
│   │   ├── routes/        # API endpoints
│   │   ├── models/        # Database models
│   │   ├── schemas/       # Pydantic schemas
│   │   └── security/      # Authentication
│   └── requirements.txt   # Python dependencies
├── client/                 # Frontend application
│   ├── index.html         # Main HTML file
│   ├── css/
│   │   └── styles.css     # Custom styles
│   ├── js/
│   │   └── app.js         # Frontend logic
│   └── images/            # Static assets
├── run_both.bat           # Windows batch script
└── run_both.ps1           # PowerShell script
```

## Development

### Prerequisites
- Python 3.8+
- Node.js (for Bootstrap, optional)

### Setup
1. Clone or download the project
2. Install Python dependencies:
   ```bash
   cd server
   pip install -r requirements.txt
   ```
3. Install frontend dependencies (optional):
   ```bash
   cd client
   npm install
   ```

### Running in Development
Use the automated scripts or follow the manual terminal commands above.

## Troubleshooting

### Server Won't Start
- Ensure Python 3.8+ is installed
- Check if port 8000 is available
- Run: `pip install -r requirements.txt`

### Client Won't Load
- Ensure port 3000 is available
- Check if the server is running on port 8000
- Try refreshing the browser

### CORS Issues
- Make sure both servers are running
- Check browser console for errors

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test both server and client
5. Submit a pull request

## License

This project is for educational purposes.