#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from my_robot_interfaces.srv import RobotTask
from queue import PriorityQueue
import threading
import time

class TaskManagementServer(Node):
    def __init__(self):
        super().__init__('task_management_server')
        self.srv = self.create_service(RobotTask, 'robot_task', self.handle_task_request)
        self.task_queue = PriorityQueue()
        self.task_counter = 0
        self.current_task = None
        self.lock = threading.Lock()
        self.processor_thread = threading.Thread(target=self.process_tasks, daemon=True)
        self.processor_thread.start()
        self.get_logger().info('Task Management Server ready')

    def handle_task_request(self, request, response):
        with self.lock:
            self.task_counter += 1
            task_id = self.task_counter

        valid_tasks = ['move', 'scan', 'report']
        if request.task_type not in valid_tasks:
            response.success = False
            response.message = f'Invalid task: {request.task_type}'
            response.task_id = -1
            response.estimated_time = 0.0
            return response

        time_map = {'move': 5.0, 'scan': 3.0, 'report': 1.0}
        estimated_time = time_map.get(request.task_type, 1.0)

        task_data = {
            'id': task_id,
            'type': request.task_type,
            'target': request.target,
            'priority': request.priority
        }
        self.task_queue.put((-request.priority, task_id, task_data))

        response.success = True
        response.message = f'Task queued: {request.task_type}'
        response.task_id = task_id
        response.estimated_time = estimated_time

        self.get_logger().info(
            f'Task {task_id} queued: {request.task_type} to {request.target} (priority: {request.priority})'
        )

        return response

    def process_tasks(self):
        while rclpy.ok():
            if not self.task_queue.empty():
                _, task_id, task_data = self.task_queue.get()
                self.execute_task(task_data)
            time.sleep(0.1)

    def execute_task(self, task_data):
        self.current_task = task_data
        self.get_logger().info(
            f'Executing task {task_data["id"]}: {task_data["type"]} - {task_data["target"]}'
        )
        time_map = {'move': 5.0, 'scan': 3.0, 'report': 1.0}
        time.sleep(time_map.get(task_data['type'], 1.0))
        self.get_logger().info(f'Task {task_data["id"]} completed')
        self.current_task = None

def main(args=None):
    rclpy.init(args=args)
    server = TaskManagementServer()
    try:
        rclpy.spin(server)
    except KeyboardInterrupt:
        pass
    finally:
        server.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
