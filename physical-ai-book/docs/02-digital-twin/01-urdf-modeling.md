# Chapter 4: Modeling a Robot with URDF

To simulate and control a robot, we first need a way to describe its physical properties, such as its links, joints, and sensors. In ROS, the standard way to do this is using the **Unified Robot Description Format (URDF)**. URDF is an XML-based file format used for describing all aspects of a robot model.

## 1. What is URDF?

URDF allows you to define:

*   **Links**: These represent the rigid bodies of the robot (e.g., the chassis, an arm segment, a wheel). Each link has an associated geometry (shape, size), inertial properties (mass, inertia), and visual properties (color, texture).
*   **Joints**: These connect two links and describe their kinematic and dynamic relationship. Joints can be of various types, such as:
    *   `revolute`: A single axis of rotation (like a hinge).
    *   `continuous`: A revolute joint with unlimited range.
    *   `prismatic`: A single axis of translation (like a piston).
    *   `fixed`: Connects two links rigidly, effectively making them one link.
*   **Sensors**: Although not directly defined as URDF tags, sensors can be attached to links. Their properties are typically described using additional XML elements or external files that are included in the URDF.

The beauty of URDF is its hierarchical structure. Links are connected by joints, forming a kinematic chain that starts from a "base_link" and branches out.

## 2. Basic URDF Structure

A URDF file starts with a `<robot>` tag, which contains all link and joint definitions.

```xml
<?xml version="1.0"?>
<robot name="my_simple_robot">

  <!-- Define a base link -->
  <link name="base_link">
    <visual>
      <geometry>
        <box size="0.6 0.4 0.2"/>
      </geometry>
      <material name="blue">
        <color rgba="0 0 0.8 1"/>
      </material>
    </visual>
    <collision>
      <geometry>
        <box size="0.6 0.4 0.2"/>
      </geometry>
    </collision>
    <inertial>
      <mass value="10"/>
      <inertia ixx="1.0" ixy="0.0" ixz="0.0" iyy="1.0" iyz="0.0" izz="1.0"/>
    </inertial>
  </link>

  <!-- Define a caster wheel link -->
  <link name="caster_wheel_link">
    <visual>
      <geometry>
        <sphere radius="0.05"/>
      </geometry>
      <material name="black">
        <color rgba="0 0 0 1"/>
      </material>
    </visual>
    <collision>
      <geometry>
        <sphere radius="0.05"/>
      </geometry>
    </collision>
    <inertial>
      <mass value="0.1"/>
      <inertia ixx="0.0001" ixy="0.0" ixz="0.0" iyy="0.0001" iyz="0.0" izz="0.0001"/>
    </inertial>
  </link>

  <!-- Connect the caster wheel to the base link -->
  <joint name="base_to_caster_joint" type="fixed">
    <parent link="base_link"/>
    <child link="caster_wheel_link"/>
    <origin xyz="-0.2 0 -0.15" rpy="0 0 0"/>
  </joint>

  <material name="blue"/>
  <material name="black"/>

</robot>
```

In this example:
*   We define two links: `base_link` and `caster_wheel_link`.
*   Each link has `visual`, `collision`, and `inertial` properties.
    *   `visual` describes how the link looks.
    *   `collision` describes its physical shape for collision detection.
    *   `inertial` describes its mass and inertia properties.
*   A `fixed` joint connects `base_link` to `caster_wheel_link`. A `fixed` joint means the two links are rigidly attached and do not move relative to each other.
*   The `origin` tag within the joint specifies the position and orientation of the `child` link relative to the `parent` link.

## 3. xacro: Simplifying URDF

Writing complex URDF files can be tedious and prone to errors, especially when dealing with repetitive structures (like multiple fingers on a hand) or parameters. **xacro** (XML Macros) is a preprocessor for URDF that allows you to use macros, properties, and mathematical expressions, making your robot descriptions more concise and easier to manage.

A typical xacro file looks like a URDF, but it uses xacro syntax for definitions and substitutions.

```xml
<?xml version="1.0"?>
<robot name="my_xacro_robot" xmlns:xacro="http://www.ros.org/wiki/xacro">

  <xacro:property name="base_width" value="0.6"/>
  <xacro:property name="base_length" value="0.4"/>
  <xacro:property name="base_height" value="0.2"/>
  <xacro:property name="base_mass" value="10"/>

  <xacro:macro name="default_inertial" params="mass">
    <inertial>
      <mass value="${mass}"/>
      <inertia ixx="${(mass/12) * (base_height*base_height + base_length*base_length)}" ixy="0.0" ixz="0.0"
               iyy="${(mass/12) * (base_width*base_width + base_length*base_length)}" iyz="0.0"
               izz="${(mass/12) * (base_width*base_width + base_height*base_height)}"/>
    </inertial>
  </xacro:macro>

  <link name="base_link">
    <visual>
      <geometry>
        <box size="${base_length} ${base_width} ${base_height}"/>
      </geometry>
      <material name="blue">
        <color rgba="0 0 0.8 1"/>
      </material>
    </visual>
    <collision>
      <geometry>
        <box size="${base_length} ${base_width} ${base_height}"/>
      </geometry>
    </collision>
    <xacro:default_inertial mass="${base_mass}"/>
  </link>

  <!-- ... other links and joints using xacro properties and macros ... -->

</robot>
```
To process an xacro file into a standard URDF file, you typically use the `xacro` command-line tool:

```bash
ros2 run xacro xacro my_xacro_robot.xacro > my_xacro_robot.urdf
```

## 4. Visualizing Your Robot Model

Before simulating, it's often useful to visualize your URDF model to ensure it looks correct. ROS 2 provides tools like `joint_state_publisher_gui` and `rviz2` for this purpose.

```bash
# To visualize a URDF file directly
ros2 launch urdf_tutorial display.launch.py model:=path/to/your/robot.urdf.xacro
```
This command will open `rviz2` and `joint_state_publisher_gui`, allowing you to see your robot and manipulate its joints.

In the next chapter, we will take our URDF model and integrate it into the Gazebo simulator to bring our robot to life in a virtual world.