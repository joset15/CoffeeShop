# Records, at configure time, the libraries of each layer and the libraries they link, for
# check_layer_links.cmake. Include it after add_subdirectory(src), when the targets exist.

# The layer of a target: the first folder under src/ of the CMakeLists.txt that creates it.
# "external" for an imported target (e.g. GoogleTest), "common" for a target in src/ itself
# (AllLayers, the precompiled headers) and "outside" for one outside src/ (apps/, tests/).
function(layer_of target out_var)
  get_target_property(aliased ${target} ALIASED_TARGET)
  if(aliased)
    set(target ${aliased})
  endif()
  get_target_property(imported ${target} IMPORTED)
  if(imported)
    set(${out_var} external PARENT_SCOPE)
    return()
  endif()
  get_target_property(dir ${target} SOURCE_DIR)
  file(RELATIVE_PATH relative "${PROJECT_SOURCE_DIR}/src" "${dir}")
  if(relative MATCHES "^\\.\\.")
    set(${out_var} outside PARENT_SCOPE)
  elseif(relative STREQUAL "")
    set(${out_var} common PARENT_SCOPE)
  else()
    string(REGEX REPLACE "/.*" "" layer "${relative}")
    set(${out_var} ${layer} PARENT_SCOPE)
  endif()
endfunction()

# The targets created in a folder and in all its subfolders.
function(targets_under dir out_var)
  get_property(targets DIRECTORY "${dir}" PROPERTY BUILDSYSTEM_TARGETS)
  get_property(subdirs DIRECTORY "${dir}" PROPERTY SUBDIRECTORIES)
  foreach(subdir IN LISTS subdirs)
    targets_under("${subdir}" sub_targets)
    list(APPEND targets ${sub_targets})
  endforeach()
  set(${out_var} ${targets} PARENT_SCOPE)
endfunction()

# Writes one line per library under src/<Layer>/: "<target> <layer>", then "<linked> <its layer>"
# for each project or imported library it links (PRIVATE, PUBLIC or INTERFACE).
function(write_layer_links file)
  targets_under("${PROJECT_SOURCE_DIR}/src" targets)
  set(text "")
  foreach(target IN LISTS targets)
    layer_of(${target} layer)
    if(layer STREQUAL "common")
      continue()
    endif()
    get_target_property(links ${target} LINK_LIBRARIES)
    get_target_property(interface_links ${target} INTERFACE_LINK_LIBRARIES)
    set(linked_targets "")
    foreach(linked IN LISTS links interface_links)
      # A static library's PRIVATE links appear as $<LINK_ONLY:name> in its interface.
      string(REGEX REPLACE "^\\$<LINK_ONLY:(.+)>$" "\\1" linked "${linked}")
      if(TARGET "${linked}") # Not NOTFOUND, system libraries or other generator expressions.
        list(APPEND linked_targets ${linked})
      endif()
    endforeach()
    # A link without PRIVATE is in both properties.
    list(REMOVE_DUPLICATES linked_targets)
    set(line "${target} ${layer}")
    foreach(linked IN LISTS linked_targets)
      layer_of(${linked} linked_layer)
      string(APPEND line " ${linked} ${linked_layer}")
    endforeach()
    string(APPEND text "${line}\n")
  endforeach()
  file(WRITE "${file}" "${text}")
endfunction()
