idf_component_register(
    SRCS "board_info_main.c"
    INCLUDE_DIRS "."
    REQUIRES esp_hw_support esp_psram heap spi_flash
)

