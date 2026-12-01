# Checks the dependency rule on the #includes of each layer (see layers.cmake): a layer only
# includes its own headers and those of the layers inside it. It also rejects relative includes
# ("../...") in include/ and src/: project headers are included from include/.
#
#   cmake -DSOURCE_DIR=<repository> -P check_layer_includes.cmake
#
# apps/ (the composition root) and the tests may include every layer, so they aren't checked.

# A script sets no policies by itself (e.g. CMP0057, for if(... IN_LIST ...)).
cmake_minimum_required(VERSION 3.25)

if(NOT DEFINED SOURCE_DIR)
  message(FATAL_ERROR "SOURCE_DIR is not set.")
endif()

include("${CMAKE_CURRENT_LIST_DIR}/layers.cmake")

set(errors "")
set(checked 0)
set(allowed "")
foreach(layer IN LISTS LAYERS)
  list(APPEND allowed ${layer})
  file(
    GLOB_RECURSE files
    LIST_DIRECTORIES false
    RELATIVE "${SOURCE_DIR}"
    "${SOURCE_DIR}/include/${layer}/*.hpp"
    "${SOURCE_DIR}/include/${layer}/*.h"
    "${SOURCE_DIR}/src/${layer}/*.hpp"
    "${SOURCE_DIR}/src/${layer}/*.h"
    "${SOURCE_DIR}/src/${layer}/*.cpp"
  )
  # Without files, the check would pass for nothing (e.g. after moving a layer's folder).
  if(NOT files)
    message(FATAL_ERROR "No files found for layer ${layer} in include/${layer} or src/${layer}.")
  endif()

  foreach(file IN LISTS files)
    math(EXPR checked "${checked} + 1")
    file(READ "${SOURCE_DIR}/${file}" text)
    # One list item per line: ";" and brackets would split or join the items, so they are
    # replaced first (an #include line never needs them back).
    string(REPLACE ";" "<semicolon>" text "${text}")
    string(REPLACE "[" "<bracket>" text "${text}")
    string(REPLACE "]" "<bracket>" text "${text}")
    string(REPLACE "\r" "" text "${text}")
    string(REPLACE "\n" ";" lines "${text}")

    set(number 0)
    foreach(line IN LISTS lines)
      math(EXPR number "${number} + 1")
      if(NOT line MATCHES "^[ \t]*#[ \t]*include[ \t]*[\"<]([^\">]+)[\">]")
        continue()
      endif()
      set(included "${CMAKE_MATCH_1}")
      if(included MATCHES "^\\.\\.?/")
        string(APPEND errors "  ${file}:${number}: relative include \"${included}\"\n")
      elseif(included MATCHES "^([^/]+)/")
        set(target_layer "${CMAKE_MATCH_1}")
        if(target_layer IN_LIST LAYERS AND NOT target_layer IN_LIST allowed)
          string(
            APPEND
            errors
            "  ${file}:${number}: ${layer} includes \"${included}\" (${target_layer})\n"
          )
        endif()
      endif()
    endforeach()
  endforeach()
endforeach()

if(errors)
  list(JOIN LAYERS ", " order)
  message(
    FATAL_ERROR
    "Dependencies must point inward (layers from the innermost: ${order}):\n${errors}"
  )
endif()
message(STATUS "${checked} files checked: every include points inward.")
