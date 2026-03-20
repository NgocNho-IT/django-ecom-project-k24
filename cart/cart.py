from store.models import ProductVariant

class Cart():
    def __init__(self, request):
        self.session = request.session
        cart = self.session.get('session_key') 
        if 'session_key' not in request.session:
            cart = self.session['session_key'] = {}
            
        self.cart = cart 
    
    def add(self, variant, quantity):
        variant_id = str(variant.id)
        product_qty = int(quantity)

        if variant_id in self.cart:
            pass
        else:
            self.cart[variant_id] = product_qty
            
        self.session.modified = True
        
    def cart_total(self):
        variant_ids = self.cart.keys()
        variants = ProductVariant.objects.filter(id__in=variant_ids)
        quantities = self.cart
        
        total = 0
        for key, value in quantities.items():
            key = int(key)
            for variant in variants:
                if variant.id == key:
                    if variant.is_sale:
                        total += (variant.sale_price * value)
                    else:
                        total += (variant.price * value)
        return total
    
    def __len__(self):
        return len(self.cart)
    
    def get_variants(self):
        variant_ids = self.cart.keys()
        variants = ProductVariant.objects.filter(id__in=variant_ids)
        return variants
    
    def get_quans(self):
        return self.cart
    
    def update(self, variant, quantity):
        variant_id = str(variant)
        product_qty = int(quantity)

        self.cart[variant_id] = product_qty
        self.session.modified = True
        return self.cart
    
    def delete(self, variant):
        variant_id = str(variant)
        if variant_id in self.cart:
            del self.cart[variant_id]
            
        self.session.modified = True