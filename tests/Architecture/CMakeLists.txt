# The Clean Architecture dependency rule as tests: dependencies point inward (see layers.cmake).
# They don't build anything: they read the sources.
add_test(
  NAME Architecture.LayerIncludes
  COMMAND
    ${CMAKE_COMMAND} -DSOURCE_DIR=${PROJECT_SOURCE_DIR} -P
    ${CMAKE_CURRENT_SOURCE_DIR}/check_layer_includes.cmake
)
