import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/v123456/DASE7503_group_project/code/esp32_chassis/test_apps/microros_serial_test/managed_components/micro-ros__micro_ros_espidf_component/micro_ros_dev/install/ament_clang_format'
