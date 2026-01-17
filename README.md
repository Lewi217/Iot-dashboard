# IoT Dashboard

[![Build Status](https://img.shields.io/badge/build-passing-brightgreen)](https://github.com/Lewi217/Iot-dashboard)
[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue)](https://www.python.org/)

### Group Members
The development and maintenance of this project are managed by the following team members:

* **Lewis Wanjohi**
* **Ephy Mucira**
* **Victor Chege**
* **Dickson Muraguri**
* **Rebecca Okoko**
* **Kindness Ebenezar**

---

## Overview

**IoT Dashboard** is an idiomatic web solution for monitoring and managing IoT devices. It provides a robust, real-time interface for visualizing sensor data, tracking device health, and interacting with remote hardware nodes. 

Built with **Python** and **Flask**, this project aims to bridge the gap between raw hardware data and actionable user insights through a clean, responsive dashboard.

## Key Features

* **Real-time Data Streams**: Seamless visualization of live metrics from IoT sensors.
* **Modular Architecture**: Easily extendable backend to support new device types and protocols.
* **Interactive UI**: A modern dashboard designed for both desktop and mobile monitoring.
* **Environment Management**: Built-in support for isolated virtual environments to ensure stable deployments.

## Getting Started

### Prerequisites
The build requires at least **Python 3.8**. It is highly recommended to use a virtual environment to manage dependencies.

### Installation

1.  **Clone the Repository**
    ```bash
    git clone [https://github.com/Lewi217/Iot-dashboard.git](https://github.com/Lewi217/Iot-dashboard.git)
    cd Iot-dashboard
    ```

2.  **Initialize Virtual Environment**
    ```bash
    # Create the environment
    python -m venv venv

    # Activate the environment
    # Windows:
    .\venv\Scripts\activate
    # Linux/MacOS:
    source venv/bin/activate
    ```

3.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

## Executing the Application

To run the IoT Dashboard locally, execute the following command from the root directory:

```bash
python app.py
