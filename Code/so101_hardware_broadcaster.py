import time
import json
import zenoh

# Optional: If you are importing lerobot components to poll your hardware, 
# you can uncomment the driver libraries below once your Feetech configurations are set up.
# from lerobot.common.robot_devices.motors.feetech import FeetechMotorsBus

def main():
    # 1. Initialize Zenoh Configuration
    print("[INFO] Configuring Zenoh session...")
    config = zenoh.Config()

    # Explicitly configure Zenoh to run in Peer-to-Peer mode.
    # This prevents the need for a separate background routing infrastructure binary.
    config.insert_json_5("mode", '"peer"')

    # 2. Open the network session
    print("[INFO] Opening Zenoh session over localhost loopback...")
    session = zenoh.open(config)

    # 3. Declare the unique key expression path for the data stream
    # This acts as the network pipeline identifier that your ROS 2 receiver script listens for.
    key_expression = "so101/joint_states"
    pub = session.declare_publisher(key_expression)
    print(f"[INFO] Zenoh broadcaster active. Streaming telemetry to: '{key_expression}'")

    # --- Hardware Initialization Placeholder ---
    # Example LeRobot bus initialization for your Feetech motors:
    # dx_bus = FeetechMotorsBus(port="/dev/ttyACM0", baudrate=1000000)
    # dx_bus.connect()

    print("[INFO] Telemetry loop started. Press Ctrl+C to terminate.")
    
    try:
        while True:
            # --- STEP A: Read the Raw Hardware ---
            # In production, you will read the actual motor positions from your bus:
            # raw_positions = dx_bus.read("present_position")
            # For testing the network pipeline, we use a dynamic array representing your 6 joints:
            t = time.time()
            current_angles = [
                0.0,                  # Joint 1 base rotation
                0.2 * (t % 5) - 0.5,  # Joint 2 lift movement loop
                -0.3 * (t % 3),       # Joint 3 elbow loop
                0.0,                  # Joint 4 wrist roll
                0.5 * (t % 4) - 1.0,  # Joint 5 wrist pitch
                0.0                   # Joint 6 gripper/tool frame
            ]
            
            # --- STEP B: Package the Telemetry Data ---
            # We serialize the floating-point list into a clean, standard JSON payload format.
            payload_dict = {"positions": current_angles}
            payload_string = json.dumps(payload_dict)
            
            # --- STEP C: Broadcast to Network ---
            # Drop the string payload directly onto the active Zenoh key path expression.
            pub.put(payload_string)
            
            # --- STEP D: Throttle Frequency ---
            # Sleep for ~33 milliseconds to maintain a stable, predictable ~30Hz stream rate.
            time.sleep(0.033)

    except KeyboardInterrupt:
        print("\n[INFO] Keyboard interrupt detected. Shutting down telemetry loop cleanly...")
    
    finally:
        # 4. Clean Network Disconnection
        print("[INFO] Closing Zenoh session channels...")
        session.close()
        print("[INFO] System offline.")

if __name__ == '__main__':
    main()