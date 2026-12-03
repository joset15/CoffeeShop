# The Clean Architecture dependency rule as tests: dependencies point inward (see layers.cmake).
# They don't build anything: they read the sources, and the links recorded when configuring.
add_test(
  NAME Architecture.LayerIncludes
  COMMAND
    ${CMAKE_COMMAND} -DSOURCE_DIR=${PROJECT_SOURCE_DIR} -P
    ${CMAKE_CURRENT_SOURCE_DIR}/check_layer_includes.cmake
)

include(${CMAKE_CURRENT_SOURCE_DIR}/layer_links.cmake)
write_layer_links(${CMAKE_CURRENT_BINARY_DIR}/layer_links.txt)
add_test(
  NAME Architecture.LayerLinks
  COMMAND
    ${CMAKE_COMMAND} -DLINKS_FILE=${CMAKE_CURRENT_BINARY_DIR}/layer_links.txt -P
    ${CMAKE_CURRENT_SOURCE_DIR}/check_layer_links.cmake
)
