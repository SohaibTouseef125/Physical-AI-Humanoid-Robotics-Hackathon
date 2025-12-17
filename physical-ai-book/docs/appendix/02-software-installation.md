# Software Installation Guide

This guide provides a detailed walkthrough of installing all the necessary software components to follow the examples and tutorials in this book. We assume you have already set up your hardware and operating system as described in the [Hardware and Workstation Setup Guide](./01-hardware-setup.md).

## 1. Install Core System Dependencies

Begin by updating your system's package list and installing essential build tools, Git, and Python development packages.

```bash
sudo apt update
sudo apt install -y build-essential git python3-pip python3-venv
```

## 2. Install ROS 2 Humble Hawksbill

ROS 2 (Robot Operating System 2) is a flexible framework for writing robot software. We will be using the Humble Hawksbill distribution. Follow these steps carefully to install it.

```bash
# Add ROS 2 repository keys
sudo apt install software-properties-common
sudo add-apt-repository universe

sudo apt update && sudo apt install curl -y
sudo curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key -o /usr/share/keyrings/ros-archive-keyring.gpg

echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros2/ubuntu $(. /etc/os-release && echo $UBUNTU_CODENAME) main" | sudo tee /etc/apt/sources.list.d/ros2.list > /dev/null

# Install ROS 2 Humble Desktop environment
sudo apt update
sudo apt install -y ros-humble-desktop

# Source ROS 2 setup script automatically on shell start
echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc
source ~/.bashrc
```

## 3. Install Gazebo Simulator

Gazebo is a powerful 3D robotics simulator. We will install the ROS 2-integrated version.

```bash
sudo apt-get install -y ros-humble-gazebo-ros-pkgs
```

## 4. Install NVIDIA Isaac Sim

NVIDIA Isaac Sim is a scalable robotics simulation application and development platform. Its installation is more involved and requires a compatible NVIDIA GPU and specific drivers.

1.  **NVIDIA Driver**: Ensure you have the latest compatible NVIDIA driver installed for your GPU (as specified in the Hardware Setup Guide).
2.  **NVIDIA Omniverse Launcher**: Download and install the [NVIDIA Omniverse Launcher](https://www.nvidia.com/omniverse/download/launcher/).
3.  **Isaac Sim Application**: Within the Omniverse Launcher, install the latest version of the Isaac Sim application. Refer to the official [NVIDIA Isaac Sim documentation](https://docs.omniverse.nvidia.com/prod_extensions/prod_extensions/ext_isaacsim/index.html) for detailed, up-to-date instructions.

## 5. Set Up the Project Repository

Clone the book's companion code repository and set up its environment.

```bash
# Clone the repository (replace with your actual repository URL)
git clone https://github.com/your-org/physical-ai-book.git
cd physical-ai-book

# Install Node.js dependencies for the Docusaurus book site
npm install
```

## 6. Run the Docusaurus Site Locally

To view the book locally on your machine, navigate to the project's root directory and run:

```bash
npm start
```

This command will build the Docusaurus site and serve it at `http://localhost:3000` (or another available port). You can then open this URL in your web browser.