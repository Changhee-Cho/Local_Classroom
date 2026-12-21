# Local Classroom

Local Classroom turns folders of local video files into a simple, offline course library. It is intended for lecture videos stored on a USB drive: the app reads the videos in place, keeps their folder structure as the course outline, and stores watch progress separately so a lesson can be resumed later.

## What it does

- Opens a local course dashboard with learning summaries grouped by the top-level video folder.
- Counts a registered course by the distinct folder immediately above its video files, rather than counting every video as a separate course.
- Shows nested folders as a collapsible outline. Folders start closed to keep large libraries tidy.
- Sorts numbered chapter folders numerically (`1`, `2`, `10`) and numbered video names in order, including names such as `1_Introduction.mp4` and `2.Lab.mp4`.
- Lets you drag lessons within their folder to set a custom order. The order is saved without renaming or moving any original files.
- Saves watch position and last watched time, displays course progress, and marks a video complete after 90% viewing.
- Opens lessons paused at the saved position. The player has previous and next lesson buttons for the current folder, a visible seek bar, total duration, current position, five-second skip controls, arrow-key seeking, and Space to play or pause.
- Lets you hide a video, remove a registered folder, or clear all registered folders from the app. These actions never delete or modify the original videos.
- Creates a portable launcher file from the dashboard. The launcher searches drive letters for the Local Classroom folder, so it can still find the USB after its drive letter changes.

## Start Local Classroom

Copy the complete `outputs` folder to the USB drive. Double-click `시작.bat` to start the local server and open the dashboard in your browser. Do not open `index.html` directly; the site needs the local server to read video files and save progress.

Python 3 must be installed on the Windows computer. The launcher uses `pythonw.exe`, so the server runs without leaving a Command Prompt window open. Use the **강의실 종료** button in the page to stop it.

## Add video folders

From the dashboard, choose **경로 추가**. A Windows folder picker opens; select the folder that contains the videos. Local Classroom scans that folder and its subfolders. Add more folders the same way if your lectures are stored in separate locations.

Choose **강의 보기** to open the player and course outline. Click a folder name to expand it. The outline starts collapsed; the arrow control beside the course list can collapse the whole list, and the button beside the player title brings it back. When collapsed, the video player uses the available browser width.

The dashboard's **최근 강의 이어보기** button opens the lesson with the most recent watch activity. Course rows show progress, total duration, and the last saved position in minutes and seconds.

## Use the USB on another computer

Keep the app and video folders together on the USB if you want the registered paths to survive a drive-letter change. Local Classroom stores paths relative to its own folder whenever the selected folder is on the same drive. Preserve the same folder layout when moving the USB between computers.

The **바로가기 만들기** button saves a small `.bat` launcher wherever you choose. It searches drive letters for the app folder, which lets you save the shortcut on the USB or another location and use it after the USB letter changes. Keep the app folder name and its location on the USB unchanged for the shortcut to find it.

A computer without Python 3 cannot run this version. A Python-free version would need to be packaged as a separate executable.

## Data and original files

The app creates these files beside `시작.bat`:

| File | Purpose |
| --- | --- |
| `강의경로.json` | Registered folder locations and videos hidden from the course list |
| `학습기록.json` | Per-video watch position, completion status, and last watched time |

The original video folders are read-only from Local Classroom's point of view. Clearing learning records only resets `학습기록.json`. Removing a course or folder only changes the app's list configuration.

## Supported video files

The library scans `.mp4`, `.m4v`, `.webm`, `.ogv`, and `.mov` files. Playback depends on the codecs supported by the browser on that computer. No internet connection or external Python package is needed.
