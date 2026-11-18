# Install script for directory: /tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include

# Set the install prefix
if(NOT DEFINED CMAKE_INSTALL_PREFIX)
  set(CMAKE_INSTALL_PREFIX "/usr/local")
endif()
string(REGEX REPLACE "/$" "" CMAKE_INSTALL_PREFIX "${CMAKE_INSTALL_PREFIX}")

# Set the install configuration name.
if(NOT DEFINED CMAKE_INSTALL_CONFIG_NAME)
  if(BUILD_TYPE)
    string(REGEX REPLACE "^[^A-Za-z0-9_]+" ""
           CMAKE_INSTALL_CONFIG_NAME "${BUILD_TYPE}")
  else()
    set(CMAKE_INSTALL_CONFIG_NAME "")
  endif()
  message(STATUS "Install configuration: \"${CMAKE_INSTALL_CONFIG_NAME}\"")
endif()

# Set the component getting installed.
if(NOT CMAKE_INSTALL_COMPONENT)
  if(COMPONENT)
    message(STATUS "Install component: \"${COMPONENT}\"")
    set(CMAKE_INSTALL_COMPONENT "${COMPONENT}")
  else()
    set(CMAKE_INSTALL_COMPONENT)
  endif()
endif()

# Is this installation the result of a crosscompile?
if(NOT DEFINED CMAKE_CROSSCOMPILING)
  set(CMAKE_CROSSCOMPILING "TRUE")
endif()

# Set default install directory permissions.
if(NOT DEFINED CMAKE_OBJDUMP)
  set(CMAKE_OBJDUMP "/tmp/codex-espressif-tools/tools/xtensa-esp-elf/esp-14.2.0_20260121/xtensa-esp-elf/bin/xtensa-esp32s3-elf-objdump")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/include/mbedtls" TYPE FILE PERMISSIONS OWNER_READ OWNER_WRITE GROUP_READ WORLD_READ FILES
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/aes.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/aria.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/asn1.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/asn1write.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/base64.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/bignum.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/block_cipher.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/build_info.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/camellia.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/ccm.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/chacha20.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/chachapoly.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/check_config.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/cipher.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/cmac.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/compat-2.x.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/config_adjust_legacy_crypto.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/config_adjust_legacy_from_psa.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/config_adjust_psa_from_legacy.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/config_adjust_psa_superset_legacy.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/config_adjust_ssl.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/config_adjust_x509.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/config_psa.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/constant_time.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/ctr_drbg.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/debug.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/des.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/dhm.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/ecdh.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/ecdsa.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/ecjpake.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/ecp.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/entropy.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/error.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/gcm.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/hkdf.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/hmac_drbg.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/lms.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/mbedtls_config.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/md.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/md5.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/memory_buffer_alloc.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/net_sockets.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/nist_kw.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/oid.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/pem.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/pk.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/pkcs12.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/pkcs5.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/pkcs7.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/platform.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/platform_time.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/platform_util.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/poly1305.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/private_access.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/psa_util.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/ripemd160.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/rsa.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/sha1.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/sha256.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/sha3.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/sha512.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/ssl.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/ssl_cache.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/ssl_ciphersuites.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/ssl_cookie.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/ssl_ticket.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/threading.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/timing.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/version.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/x509.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/x509_crl.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/x509_crt.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/mbedtls/x509_csr.h"
    )
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/include/psa" TYPE FILE PERMISSIONS OWNER_READ OWNER_WRITE GROUP_READ WORLD_READ FILES
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/psa/build_info.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/psa/crypto.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/psa/crypto_adjust_auto_enabled.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/psa/crypto_adjust_config_dependencies.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/psa/crypto_adjust_config_key_pair_types.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/psa/crypto_adjust_config_synonyms.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/psa/crypto_builtin_composites.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/psa/crypto_builtin_key_derivation.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/psa/crypto_builtin_primitives.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/psa/crypto_compat.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/psa/crypto_config.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/psa/crypto_driver_common.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/psa/crypto_driver_contexts_composites.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/psa/crypto_driver_contexts_key_derivation.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/psa/crypto_driver_contexts_primitives.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/psa/crypto_extra.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/psa/crypto_legacy.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/psa/crypto_platform.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/psa/crypto_se_driver.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/psa/crypto_sizes.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/psa/crypto_struct.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/psa/crypto_types.h"
    "/tmp/codex-esp-idf-v5.5.5/components/mbedtls/mbedtls/include/psa/crypto_values.h"
    )
endif()

