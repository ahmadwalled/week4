#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from my_robot_interfaces.srv import RobotTask

class TaskClient(Node):
    def __init__(self):
        super().__init__('task_client')
        self.client = self.create_client(RobotTask, 'robot_task')
        if not self.client.wait_for_service(timeout_sec=5.0):
            self.get_logger().error('Service not available')
            raise RuntimeError('Service unavailable')
        self.get_logger().info('Task client ready')

    def send_task(self, task_type, target, priority):
        request = RobotTask.Request()
        request.task_type = task_type
        request.target = target
        request.priority = priority
        future = self.client.call_async(request)
        future.add_done_callback(self.response_callback)
        return future

    def response_callback(self, future):
        try:
            response = future.result()
            if response.success:
                self.get_logger().info(
                    f'Task accepted: id={response.task_id}, eta={response.estimated_time}, message={response.message}'
                )
            else:
                self.get_logger().warn(f'Task rejected: {response.message}')
        except Exception as e:
            self.get_logger().error(f'Service call failed: {e}')

    def send_multiple_tasks(self):
        tasks = [
            ('move', 'warehouse', 8),
            ('scan', 'area_a', 9),
            ('move', 'station_1', 5),
            ('report', 'central', 3)
        ]
        for task_type, target, priority in tasks:
            self.send_task(task_type, target, priority)

def main(args=None):
    rclpy.init(args=args)
    node = TaskClient()
    node.send_multiple_tasks()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
