import sys
import json
import zenoh

def main():
    print("[CATCHER] Booting Zenoh pipeline...", flush=True)
    config = zenoh.Config()
    # Force catcher to host a direct local TCP server
    config.insert_json5("listen/endpoints", '["tcp/127.0.0.1:7447"]')
    
    session = zenoh.open(config)
    pub = session.declare_publisher("so101/joint_states")
    
    print("[CATCHER] Ready! Listening to LeRobot's official teleop stream...", flush=True)
    
    while True:
        line = sys.stdin.readline()
        if not line:
            break
            
        if "position" in line:
            try:
                data = json.loads(line.strip())
                raw_positions = data.get("position", [])
                
                if raw_positions:
                    pub.put(json.dumps({"positions": raw_positions}))
                    print(f"[CATCHER] Captured text stream & broadcasted: {raw_positions}", flush=True)
            except Exception as e:
                pass

if __name__ == '__main__':
    main()