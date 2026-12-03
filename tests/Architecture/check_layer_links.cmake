# Checks the dependency rule on the libraries' links (see layers.cmake): a layer's library only
# links libraries of its own layer, of the layers inside it, or from outside the project (imported,
# e.g. GoogleTest). The links are read from the file that layer_links.cmake writes at configure
# time.
#
#   cmake -DLINKS_FILE=<build>/tests/Architecture/layer_links.txt -P check_layer_links.cmake

# A script sets no policies by itself (e.g. CMP0057, for if(... IN_LIST ...)).
cmake_minimum_required(VERSION 3.25)

if(NOT DEFINED LINKS_FILE)
  message(FATAL_ERROR "LINKS_FILE is not set.")
endif()

include("${CMAKE_CURRENT_LIST_DIR}/layers.cmake")

file(STRINGS "${LINKS_FILE}" lines)
# Without libraries, the check would pass for nothing.
if(NOT lines)
  message(FATAL_ERROR "No libraries found in ${LINKS_FILE}.")
endif()

set(errors "")
set(libraries 0)
set(links 0)
foreach(line IN LISTS lines)
  string(REPLACE " " ";" fields "${line}")
  list(POP_FRONT fields target layer)
  math(EXPR libraries "${libraries} + 1")
  if(NOT layer IN_LIST LAYERS)
    string(APPEND errors "  ${target}: it is in src/${layer}/, which isn't a layer.\n")
    continue()
  endif()
  list(FIND LAYERS ${layer} layer_index)

  while(fields)
    list(POP_FRONT fields linked linked_layer)
    math(EXPR links "${links} + 1")
    if(linked_layer STREQUAL "external")
      continue()
    endif()
    list(FIND LAYERS "${linked_layer}" linked_index)
    if(linked_index EQUAL -1)
      string(APPEND errors "  ${target} (${layer}) links ${linked}, which isn't in a layer.\n")
    elseif(linked_index GREATER layer_index)
      string(APPEND errors "  ${target} (${layer}) links ${linked} (${linked_layer}).\n")
    endif()
  endwhile()
endforeach()

if(errors)
  list(JOIN LAYERS ", " order)
  message(
    FATAL_ERROR
    "Dependencies must point inward (layers from the innermost: ${order}):\n${errors}"
  )
endif()
message(STATUS "${libraries} libraries and ${links} links checked: every link points inward.")
