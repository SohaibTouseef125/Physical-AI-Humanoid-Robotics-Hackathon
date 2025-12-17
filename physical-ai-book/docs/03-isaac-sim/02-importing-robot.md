# Importing Your URDF Robot into Isaac Sim

NVIDIA Isaac Sim, built on the Omniverse platform, offers robust capabilities for importing and simulating robots defined in various formats, including URDF. While Isaac Sim primarily works with Universal Scene Description (USD) files, it provides built-in tools to convert and import URDF models, allowing you to bring your existing robot descriptions into its advanced simulation environment.

## 1. Preparing Your URDF/xacro Model

Ensure your URDF or xacro model is well-formed and includes all necessary links, joints, and potentially Gazebo-specific extensions for sensors and controllers (as we discussed in [Chapter 4: Modeling a Robot with URDF](../02-digital-twin/01-urdf-modeling.md)). Isaac Sim's URDF importer will use this information to construct your robot in the USD stage.

For our humanoid robot, we have `humanoid.urdf.xacro` with integrated Gazebo plugins for IMU and camera.

## 2. Using the URDF Importer Extension in Isaac Sim

Isaac Sim provides a dedicated extension for importing URDF files.

### Steps within Isaac Sim:

1.  **Launch Isaac Sim**: Start the Isaac Sim application from the NVIDIA Omniverse Launcher.
2.  **Enable URDF Importer Extension**:
    *   Go to **Window -> Extensions**.
    *   Search for "URDF Importer" and ensure it is enabled.
3.  **Open URDF Importer**:
    *   Go to **Window -> ROS -> URDF Importer**. This will open a dedicated panel.
4.  **Load Your URDF/xacro File**:
    *   In the URDF Importer panel, click the folder icon next to "Input File".
    *   Navigate to your `humanoid.urdf.xacro` file: `D:/hackathon/AI_Humanoid_Robotics/physical-ai-book/code-examples/ch04/humanoid.urdf.xacro`. (Note: You'll typically navigate to your ROS 2 workspace where your package lives).
    *   Isaac Sim's importer can directly process xacro files.
5.  **Configure Import Options**:
    *   **Output Directory**: Specify a location in your Omniverse Nucleus server (e.g., `omniverse://localhost/Library/Robots/humanoid_robot`) or a local folder where the converted USD model will be saved.
    *   **Fix Base Link**: If your robot doesn't have an explicit fixed base link (e.g., a floating base robot), you might want to enable this option to attach it to the world for initial inspection.
    *   **Merge Fixed Joints**: Often useful to simplify the USD model by merging links connected by fixed joints.
    *   **Self Collision**: Enable if you want to activate self-collision detection for your robot.
    *   **Create Physics**: Ensure this is checked to enable physics simulation for your robot.
6.  **Import**: Click the "Import" button.

Isaac Sim will process your URDF/xacro file, convert it into a USD asset, and load it into the current stage. You should see your humanoid robot appear in the viewport.

## 3. Post-Import Adjustments (Optional but Recommended)

After importing, you might need to make some adjustments:

*   **Scaling**: Sometimes, models might appear too large or too small. You can select the robot's root prim and adjust its scale.
*   **Materials and Textures**: URDF visual properties are often basic. You might want to assign more realistic materials or textures using Omniverse's material editor for better photorealism.
*   **Joint Control**: Verify that all joints are correctly recognized and controllable. You can use the "Joint State" panel (Window -> Simulation -> Joint State) to inspect and manipulate joint values.
*   **Physics Properties**: Fine-tune physics properties like friction, damping, and collision shapes for more accurate simulation behavior.

## 4. Connecting with ROS 2

Once your robot is successfully imported and appears in Isaac Sim, the next step is to connect it to the ROS 2 ecosystem. Isaac Sim provides an **ROS 2 Bridge** extension that allows the simulated robot's sensors to publish data to ROS 2 topics and enables ROS 2 control commands to move the robot's joints.

In the next chapter, we will delve into using Isaac ROS to enable perception capabilities for our simulated humanoid, leveraging the sensor data published via the ROS 2 Bridge.