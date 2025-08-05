# Front Lever Analysis Tool

This project uses MediaPipe to analyze videos of the front lever, a calisthenics exercise. It tracks the athlete's pose to determine hold duration, difficulty, and a session score based on a biomechanical model.

The tool features a real-time UI overlay on the processed video, showing status, timers, and performance metrics.

## Features

-   **Pose Detection**: Uses MediaPipe Pose for robust body landmark tracking, even with partial occlusion.
-   **Biomechanical Analysis**: Automatically calibrates to the user's body proportions to calculate a physics-based difficulty score.
-   **Real-time UI**: Overlays key metrics like hold time, difficulty percentage, and total score onto the output video.
-   **Glow Effect**: Adds a visual "halo" around the detected person for better focus.
-   **Debug Mode**: An optional skeleton view to visualize the pose landmarks for troubleshooting.

## Setup and Installation

1.  **Clone the repository:**
    ```bash
    git clone <your-repository-url>
    cd front_lever_analyzer
    ```

2.  **Create and activate a virtual environment (Recommended):**
    ```bash
    python -m venv venv
    # On Windows
    .\venv\Scripts\activate
    # On macOS/Linux
    source venv/bin/activate
    ```

3.  **Install dependencies:**
    The required packages are listed in `requirements.txt`. Install them using pip.
    ```bash
    pip install -r requirements.txt
    ```

## How to Use

1.  **Place videos**: Add the videos you want to analyze into the `input/` folder.

2.  **Run the script**: Execute the main script from the project's root directory.
    ```bash
    python src/main.py
    ```

3.  **Follow prompts**:
    -   A file dialog will open for you to select a video from the `input/` folder.
    -   The terminal will then ask if you want to enable debug mode.
    -   The analysis will begin, and a new video with the UI overlay will be saved in the `output/` folder.