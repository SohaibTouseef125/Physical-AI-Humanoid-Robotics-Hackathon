# Hardware and Workstation Setup Guide

To ensure a smooth learning experience and successful execution of the examples in this book, it is crucial to set up your hardware and workstation correctly. This guide outlines the recommended specifications and necessary configurations.

## 1. Operating System

All instructions and examples in this book are developed and tested on:

*   **Ubuntu 22.04 LTS (Jammy Jellyfish)**.

While other Linux distributions or even Windows Subsystem for Linux (WSL) might work, we highly recommend using Ubuntu 22.04 LTS to minimize potential compatibility issues. Familiarity with the Linux command line is assumed.

## 2. Graphics Processing Unit (GPU)

A powerful NVIDIA GPU is essential for running physics simulations and AI inference tasks, especially with NVIDIA Isaac Sim.

*   **Recommended GPU**: **NVIDIA RTX series GPU (RTX 3060 or higher)**.
*   **Drivers**: Ensure you have the **latest proprietary NVIDIA drivers** installed for your GPU. Outdated drivers can lead to performance issues or software incompatibilities.

## 3. General Workstation Specifications

*   **Processor**: A modern multi-core processor (Intel Core i7/i9 or AMD Ryzen 7/9 equivalent or newer).
*   **RAM**: At least 32 GB of RAM is highly recommended for running complex simulations and development environments.
*   **Storage**: A fast Solid State Drive (SSD) with at least 200 GB of free space. This is critical for quick loading times of large simulation assets and development tools.

## 4. Primary Robot Hardware for Demonstration

While the book primarily focuses on simulation, our examples are inspired by and aim to be transferable to real-world robots. The primary demonstration platforms referenced in our simulated environments are:

*   **Unitree Go2 quadruped**: A popular and accessible four-legged robot.
*   **Virtual Humanoid (based on Robotis OP3)**: A classic humanoid reference platform.

These choices allow us to cover both legged and humanoid robotics challenges within the book. The specific versions of simulation software (like NVIDIA Isaac Sim) used for examples will be explicitly mentioned in relevant chapters, as these tools evolve rapidly. Always aim to use the latest officially released versions for best compatibility and features, adjusting for potential API changes if necessary.