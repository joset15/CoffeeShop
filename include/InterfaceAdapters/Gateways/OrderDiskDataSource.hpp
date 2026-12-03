#ifndef ORDERDISKDATASOURCE_HPP
#define ORDERDISKDATASOURCE_HPP

#include "InterfaceAdapters/IOrderDataSource.hpp"

namespace coffee_shop::interface_adapters::gateways
{
/// @brief Would store the orders on disk. Not implemented yet: storing the
/// orders is parked (see "Gotchas" in AGENTS.md).
class OrderDiskDataSource : public IOrderDataSource
{
public:
  /// @brief Creates the data source.
  OrderDiskDataSource();
};
} // namespace coffee_shop::interface_adapters::gateways

#endif // ORDERDISKDATASOURCE_HPP
