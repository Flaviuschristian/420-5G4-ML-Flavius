cmake_minimum_required(VERSION 3.21)
project(bibliotheque)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED YES)
set(CMAKE_CXX_EXTENSIONS NO)

# Sources de la logique C++ (hors main.cpp)
set(CORE_SOURCES
    book.cpp
    user.cpp
    library.cpp
    filemanager.cpp
)

# Executable CLI
add_executable(${PROJECT_NAME} main.cpp ${CORE_SOURCES})

# flag pour tous les warnings possible
target_compile_options(${PROJECT_NAME} PRIVATE -Wall -Wextra -Wpedantic)

# Module Python (pybind11) : utilise en priorite le pybind11 du Python fourni
if(Python_EXECUTABLE)
    execute_process(
        COMMAND ${Python_EXECUTABLE} -m pybind11 --cmakedir
        OUTPUT_VARIABLE PYBIND11_CMAKE_DIR
        OUTPUT_STRIP_TRAILING_WHITESPACE
        RESULT_VARIABLE PYBIND11_CMAKEDIR_RESULT
        ERROR_QUIET
    )
    if(PYBIND11_CMAKEDIR_RESULT EQUAL 0)
        list(PREPEND CMAKE_PREFIX_PATH "${PYBIND11_CMAKE_DIR}")
    endif()
endif()

find_package(pybind11 CONFIG QUIET)

if(pybind11_FOUND)
    pybind11_add_module(bibliotheque_py bindings.cpp ${CORE_SOURCES})
    target_compile_options(bibliotheque_py PRIVATE -Wall -Wextra -Wpedantic)
    set_target_properties(bibliotheque_py PROPERTIES
        LIBRARY_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}"
    )
else()
    message(WARNING "pybind11 introuvable : le module Python bibliotheque_py ne sera pas construit.")
endif()
