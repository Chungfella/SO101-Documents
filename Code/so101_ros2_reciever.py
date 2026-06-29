import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
import zenoh
import json

class So101Ros2Receiver(Node):
    def __init__(self):
        super().__init__('so101_ros2_receiver')
        self.joint_pub = self.create_publisher(JointState, '/joint_states', 10)
        
        # Exact joint names extracted from your active URDF screenshot
        self.joint_names = [
            "gripper",
            "wrist_roll",
            "wrist_flex",
            "elbow_flex",
            "shoulder_lift",
            "shoulder_pan"
        ]
        
        self.get_logger().info("Initializing Zenoh network session...")
        
        config = zenoh.Config()
        config.insert_json5("connect/endpoints", '["tcp/127.0.0.1:7447"]')
        
        self.session = zenoh.open(config)
        self.sub = self.session.declare_subscriber("so101/joint_states", self.zenoh_callback)
        
        self.get_logger().info("System Armed: Listening for telemetry on 'so101/joint_states'")

    def zenoh_callback(self, sample):
        try:
            payload_str = bytes(sample.payload).decode('utf-8')
            data = json.loads(payload_str)
            positions = data.get("positions", [])
            
            if len(positions) == len(self.joint_names):
                ros_msg = JointState()
                ros_msg.header.stamp = self.get_clock().now().to_msg()
                ros_msg.name = self.joint_names
                ros_msg.position = [float(val) for val in positions]
                
                self.joint_pub.publish(ros_msg)
                self.get_logger().info(f"✔ Network Packet Injected to RViz: {positions}")
            else:
                self.get_logger().warn(f"Received position array length mismatch: expected {len(self.joint_names)}, got {len(positions)}")
        except Exception as e:
            self.get_logger().error(f"Error in Zenoh callback processing: {str(e)}")

    def destroy_node(self):
        if hasattr(self, 'session'):
            self.session.close()
        super().destroy_node()

def main(args=None):
    rclpy.init(args=args)
    node = So101Ros2Receiver()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()

if __name__ == '__main__':
    main()