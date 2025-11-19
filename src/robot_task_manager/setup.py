from setuptools import setup

package_name = 'robot_task_manager'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='ahmad',
    maintainer_email='ahmad@example.com',
    description='Robot task management system using ROS2 services',
    license='TODO',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'task_server = robot_task_manager.task_server:main',
            'task_client = robot_task_manager.task_client:main',
        ],
    },
)
