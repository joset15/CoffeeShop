#ifndef IORDERDATASOURCE_HPP
#define IORDERDATASOURCE_HPP

#include "Domain/Beverages/IBeverage.hpp"

namespace coffee_shop::interface_adapters
{
/// @brief Where the orders would be stored, e.g. on disk. Not used yet:
/// storing the orders is parked (see "Gotchas" in AGENTS.md).
class IOrderDataSource
{
public:
  /// @brief Allows deleting an implementation through this interface.
  virtual ~IOrderDataSource() = default;

  /// @brief Stores an order.
  /// @param newBeverage The ordered beverage.
  /// @return True if it was stored.
  virtual bool save(const domain::IBeverage &newBeverage) = 0;
};
} // namespace coffee_shop::interface_adapters

#endif // IORDERDATASOURCE_HPP
