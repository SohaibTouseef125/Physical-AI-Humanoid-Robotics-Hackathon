# Setup Validation Checklist

This checklist helps you verify that your hardware and software environment is correctly set up according to the [Hardware and Workstation Setup Guide](./01-hardware-setup.md) and the [Software Installation Guide](./02-software-installation.md). Go through each item and mark it as complete once you have verified it.

## Hardware Setup Verification

*   **Operating System**: Have you installed **Ubuntu 22.04 LTS (Jammy Jellyfish)**?
    *   [ ] Yes, my system is running Ubuntu 22.04 LTS.
*   **GPU**: Do you have an **NVIDIA RTX series GPU (RTX 3060 or higher)** installed?
    *   [ ] Yes, I have a compatible NVIDIA RTX GPU.
*   **NVIDIA Drivers**: Are the **latest proprietary NVIDIA drivers** installed for your GPU?
    *   [ ] Yes, NVIDIA drivers are up to date.
*   **Processor**: Do you have a modern multi-core processor (e.g., Intel Core i7/i9 or AMD Ryzen 7/9 equivalent or newer)?
    *   [ ] Yes, my processor meets the recommendations.
*   **RAM**: Do you have at least **32 GB of RAM**?
    *   [ ] Yes, my system has sufficient RAM.
*   **Storage**: Do you have an **SSD with at least 200 GB of free space**?
    *   [ ] Yes, I have ample and fast storage.

## Software Installation Verification

*   **Core Dependencies**: Have you installed `build-essential`, `git`, `python3-pip`, and `python3-venv`?
    *   [ ] Yes, core system dependencies are installed.
*   **ROS 2 Humble**: Is ROS 2 Humble Hawksbill installed and sourced correctly in your `~/.bashrc`?
    *   [ ] Yes, `ros2` commands (e.g., `ros2 help`) work in a new terminal.
*   **Gazebo Simulator**: Is Gazebo installed and can you launch it?
    *   [ ] Yes, I can open Gazebo (e.g., by typing `gazebo` in the terminal).
*   **NVIDIA Isaac Sim**:
    *   Have you installed the **NVIDIA Omniverse Launcher**?
        *   [ ] Yes, Omniverse Launcher is installed.
    *   Have you installed the **latest version of Isaac Sim** via the Omniverse Launcher?
        *   [ ] Yes, Isaac Sim is installed.
    *   Can you launch Isaac Sim and create a new project?
        *   [ ] Yes, Isaac Sim launches and is functional.
*   **Project Repository**: Have you cloned the book's repository and run `npm install` inside it?
    *   [ ] Yes, the project repository is set up and Node.js dependencies are installed.
*   **Docusaurus Site**: Can you run the Docusaurus site locally?
    *   [ ] Yes, `npm start` successfully launches the site at `http://localhost:3000`.

---

If you have checked "Yes" for all items, your environment is ready to proceed with the chapters in this book! If you encountered any issues, please revisit the respective installation guides.