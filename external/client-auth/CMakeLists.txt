cmake_minimum_required(VERSION 3.15)

# This directory is a build integration point, not an open-source replacement
# for the proprietary CoD4x client authentication provider.
if(COD4X_CLIENT_AUTH_SOURCE_DIR)
    get_filename_component(_auth_source "${COD4X_CLIENT_AUTH_SOURCE_DIR}" ABSOLUTE)
    if(NOT EXISTS "${_auth_source}/CMakeLists.txt")
        message(FATAL_ERROR
            "COD4X_CLIENT_AUTH_SOURCE_DIR must point to an authorized client-auth "
            "checkout containing CMakeLists.txt: ${_auth_source}")
    endif()
    message(STATUS "Using authorized local CoD4x authentication provider: ${_auth_source}")
    add_subdirectory("${_auth_source}" "${CMAKE_CURRENT_BINARY_DIR}/provider")
else()
    # Only use this source if the developer already has authorized SSH access.
    # This Git repository isn't distributed with the public client source.
    include(FetchContent)
    FetchContent_Declare(client-auth
        GIT_REPOSITORY git@github.com:callofduty4x/client-auth.git
        GIT_TAG        39b9637e9391072ce2bd1beded38da80ac52d3ae
    )
    FetchContent_MakeAvailable(client-auth)
endif()
