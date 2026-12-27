# AI Selfie Drone: gesture control and face tracking

A Python prototype for the **PX4 x500 in Gazebo simulation**. The Windows webcam supplies the images. Python sends flight commands to PX4 through MAVSDK and MAVLink. Run **one mode at a time**: both use the same camera and UDP port.

**Simulation only.** This project has not been validated on a physical aircraft. The autonomous script arms and takes off as soon as it connects, before it finds a face. Use an isolated simulator with no hardware connected.

## Setup

The development setup used Windows, Python 3.10, Ubuntu in WSL2, PX4 SITL, Gazebo and QGroundControl. Install [PX4 and Gazebo](https://docs.px4.io/main/en/sim_gazebo_gz/) in WSL first. From **Windows Command Prompt** in the project root, create the two environments once:

~~~bat
py -3.10 -m venv drone_env
drone_env\Scripts\python.exe -m pip install -r requirements.txt
py -3.10 -m venv gesture_env
gesture_env\Scripts\python.exe -m pip install -r requirements-gesture.txt
~~~

Use the matching environment for each script. InsightFace may require C++ build tools on Windows. The first vision run may download model weights. Check the model licences before using them outside a research project.

## Start the simulator

Open QGroundControl, then run this in **WSL** from the PX4 source directory:

~~~sh
cd ~/PX4-Autopilot
PX4_GZ_WORLD=baylands PX4_NET_INTERFACE=eth0 make px4_sitl gz_x500
~~~

Wait for PX4 to report readiness. Start either mode below from the repository root. If the Windows program is still waiting for PX4, see [Connecting WSL to Windows](#connecting-wsl-to-windows).

## Mode 1: hand gestures

In **Windows CMD 1**, make sure no previous controller is running. Clear any stale command before starting:

~~~bat
if exist src\gesture_command.txt del src\gesture_command.txt
drone_env\Scripts\activate
python src\test_mavsdk.py
~~~

In **Windows CMD 2**, from the same project root:

~~~bat
gesture_env\Scripts\activate
python src\gesture_recognition.py
~~~

MediaPipe detects hand landmarks. The recognizer writes each changed command to `src/gesture_command.txt` and the controller reads it about every 100 ms. The thumb check assumes a particular hand orientation. Verify the displayed command before relying on it.

| Raised fingers | Command |
| --- | --- |
| 0 (fist) | Land |
| 1 | Take off |
| 2 | Forward |
| 3 | Right |
| 4 | Left |
| 5 | Backward |
| No hand detected | Request hover while airborne |

The controller waits for at least 2 m relative altitude before starting Offboard mode. Direction commands request 1 m/s relative to the simulated drone. **Land and confirm touchdown before closing the camera.** Pressing Esc closes the recognizer but does not clear its last command. If the recognizer stops unexpectedly, use QGroundControl to land the simulated vehicle.

## Mode 2: face tracking

Use a clear photo of one consenting subject. Save it locally as `database/target.jpg` inside the project root. The registration script selects the largest face. Run it **each time you replace the photo**, since changing the JPEG alone does not update the stored embedding.

~~~bat
drone_env\Scripts\activate
python vision\register_face.py
~~~

Check for `TARGET REGISTERED SUCCESSFULLY` and a nonempty `database/target_embedding.npy`. If the file is missing or empty, run registration again. For a camera-only check without starting a flight, run `python vision\face_detector.py` and press Esc to finish. Its 0.55 threshold is lower than the mission's 0.75 threshold.

With the simulator ready and the camera free, use the same activated `drone_env` terminal:

~~~bat
python autonomous_main.py
~~~

YOLOv8n detects people, ByteTrack assigns track IDs, and InsightFace (buffalo_l) compares a detected face to the registered embedding using cosine similarity. A score of at least 0.75 locks the associated person. The score is a match measure, not an accuracy estimate.

The mission switches between SEARCH and FOLLOW. SEARCH requests a 20°/s yaw rate. FOLLOW uses the person's bounding box center and width to produce bounded velocity commands. The controller uses proportional gains, not full PID feedback. The webcam is fixed to the computer, so the simulated drone's motion does not change the camera view. Press Esc in the tracker window to request mission cleanup, then confirm landing in QGroundControl.

## Connecting WSL to Windows

Both flight controllers listen on Windows UDP port 14540. QGroundControl uses a separate link on port 14550. In a second WSL terminal, run `ip route show default`. For the usual WSL2 NAT setup, use the address after `via` as the Windows host IP. If MAVSDK remains disconnected, replace `WINDOWS_HOST_IP` below with that address and run these commands at the simulator's **pxh>** prompt, not in Bash:

~~~text
mavlink stop -u 14580
mavlink start -u 14580 -t WINDOWS_HOST_IP -o 14540 -m onboard -f
mavlink status
~~~

Check for traffic on the onboard link (local port 14580, remote port 14540). Do not run another MAVSDK server on the same port.

## Project files

- `src/gesture_recognition.py` and `src/test_mavsdk.py`: the two gesture processes.
- `autonomous_main.py` and `mission/`: mission startup, state transitions and cleanup.
- `vision/`: registration, tracking, target lock and movement calculations.
- `src/drone_controller.py`: MAVSDK connection and autonomous flight commands.
- [Final review presentation](docs/final%20review.pptx).

Other scripts in `src/` and `vision/` are earlier experiments. Some use optional packages such as DeepFace or keyboard and are not part of the two setups above.

**S Yashas** · Artificial Intelligence & Data Science, SJC Institute of Technology · [GitHub](https://github.com/yashas067) · [LinkedIn](https://www.linkedin.com/in/s-yashas-312536389)
