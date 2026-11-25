idf_component_register(
    SRCS "chassis_control.c"
    INCLUDE_DIRS "include"
    REQUIRES encoder pwm_motor esp_timer freertos log
    PRIV_REQUIRES imu
)
