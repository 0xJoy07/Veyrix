from shared.database.connection import connect
from features.catalog.catalog_repository import Catalog
from features.cart.cart_service import CartService
from features.orders.order_service import OrderService

class Runtime:
    def __init__(self, config, secrets):
        self.config, self.secrets = config, secrets
        self.engine = connect(config, secrets)
        self.closed = False
        try:
            self.catalog = Catalog(self.engine, config)
            self.cart = CartService(self.catalog)
            self.orders = OrderService(self.engine, config, self.catalog)
        except BaseException:
            self.engine.dispose()
            raise

    def close(self):
        if self.closed:
            return
        self.closed = True
        self.engine.dispose()
        self.secrets.clear_session()
