cmake_minimum_required(VERSION 3.16)
project(si_foundations_native VERSION 0.1.0 LANGUAGES C CXX)
include(CTest)

add_library(si_foundations STATIC src/assessment.c)
target_include_directories(si_foundations PUBLIC
    $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
    $<INSTALL_INTERFACE:include>)
set_target_properties(si_foundations PROPERTIES C_STANDARD 11 C_STANDARD_REQUIRED YES
    C_EXTENSIONS NO POSITION_INDEPENDENT_CODE ON)
target_compile_features(si_foundations INTERFACE c_std_11 cxx_std_17)

add_executable(si_assessment_example examples/assessment.cpp)
target_link_libraries(si_assessment_example PRIVATE si_foundations)
set_target_properties(si_assessment_example PROPERTIES CXX_STANDARD 17
    CXX_STANDARD_REQUIRED YES CXX_EXTENSIONS NO)

if(BUILD_TESTING)
    # Legacy reducer remains a separate test-only target.
    add_library(si_legacy_test STATIC src/legacy_verdict.c)
    target_include_directories(si_legacy_test PRIVATE include)
    set_target_properties(si_legacy_test PROPERTIES C_STANDARD 11 C_STANDARD_REQUIRED YES C_EXTENSIONS NO)
    add_executable(si_test_c tests/test_assessment.c)
    target_link_libraries(si_test_c PRIVATE si_foundations si_legacy_test)
    add_executable(si_test_cpp tests/test_assessment_cpp.cpp)
    target_link_libraries(si_test_cpp PRIVATE si_foundations)
    set_target_properties(si_test_c PROPERTIES C_STANDARD 11 C_STANDARD_REQUIRED YES C_EXTENSIONS NO)
    set_target_properties(si_test_cpp PROPERTIES CXX_STANDARD 17 CXX_STANDARD_REQUIRED YES CXX_EXTENSIONS NO)
    add_test(NAME si_c11 COMMAND si_test_c)
    add_test(NAME si_cpp17 COMMAND si_test_cpp)
    add_test(NAME si_example COMMAND si_assessment_example)
endif()

include(GNUInstallDirs)
install(TARGETS si_foundations ARCHIVE DESTINATION ${CMAKE_INSTALL_LIBDIR})
install(FILES include/si_foundations/assessment.h include/si_foundations/assessment.hpp
    DESTINATION ${CMAKE_INSTALL_INCLUDEDIR}/si_foundations)
