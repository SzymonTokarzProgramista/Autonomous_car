# Autonomous Differential-Drive Robot with RL and ROS2

## Overview
This project implements a modular microservice-based architecture for training and deploying reinforcement learning (RL) policies to control a small differential-drive robot. The robot uses a Raspberry Pi for perception and decision making, and an ESP8266 microcontroller to drive the motors through an H-bridge.  

The system is designed to:
- Train RL policies in **ROS2 + Gazebo** simulation.
- Deploy trained models to a real robot using **Docker Compose** microservices.
- Provide a clear separation of perception, policy inference, safety checks, and motor control.

## System Architecture
The system is divided into independent services, each running in a dedicated Docker container.

### Simulation (x86_64)
- **Gazebo Service**: Provides the simulation world and differential-drive robot model.
- **Perception Service**: Converts camera or depth images into a simplified LiDAR-like scan.
- **RL Training Service**: Trains a Soft Actor-Critic (SAC) agent using ROS2 topics.

### Runtime (ARM64 / Raspberry Pi)
- **Perception Service**: Processes camera images into scan-like observations.
- **Policy Service**: Runs the trained ONNX model to generate control commands.
- **Safety Shield Service**: Filters commands to enforce safe stopping and slowing near obstacles.
- **UART Bridge Service**: Sends velocity commands to the ESP8266 over UART.

### ESP8266
- Receives velocity and angular velocity commands.
- Converts them into left and right motor PWM signals.
- Includes a watchdog for emergency stop if commands are lost.


## Requirements
- **Host PC (for simulation and training)**:
  - ROS2 Humble
  - Docker and Docker Compose
  - GPU optional (CPU training supported)

- **Raspberry Pi (runtime)**:
  - Raspberry Pi 4 or 5 with 64-bit OS
  - Docker and Docker Compose
  - USB camera or CSI camera
  - Connection to ESP8266 via UART

- **Robot hardware**:
  - ESP8266 (NodeMCU/Wemos)
  - H-bridge motor driver (e.g., TB6612FNG)
  - Two DC motors per side (differential drive)
  - Power supply for motors and logic
  - Shared ground between Raspberry Pi, ESP8266, and motor driver

## Quick Start

### Simulation and Training
```bash
cd compose
docker compose -f docker-compose.sim.yml build
docker compose -f docker-compose.sim.yml up

