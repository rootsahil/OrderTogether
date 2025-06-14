export function applyDiscountsToCartItems(cartItems) {
    const itemsByProduct = {};
  
    cartItems.forEach(item => {
      const productId = item.product.id;
      if (!itemsByProduct[productId]) {
        itemsByProduct[productId] = [];
      }
      itemsByProduct[productId].push(item);
    });
  
    Object.keys(itemsByProduct).forEach(productId => {
      const items = itemsByProduct[productId];
      const product = items[0].product;
  
      if (!product.offer) return;
  
      const offerMatch = product.offer.match(/(\\d+)\\s+for\\s+£?(\\d+(?:\\.\\d+)?)/);
      if (!offerMatch) return;
  
      const buyQuantity = parseInt(offerMatch[1]);
      const totalPayAmount = parseFloat(offerMatch[2]);
  
      const itemsByUser = {};
      items.forEach(item => {
        const userKey = item.basket;
        if (!itemsByUser[userKey]) itemsByUser[userKey] = [];
        itemsByUser[userKey].push(item);
      });
  
      let processedItems = [];
      let remainingItems = [];
  
      Object.keys(itemsByUser).forEach(userKey => {
        const userItems = itemsByUser[userKey];
        userItems.sort((a, b) => new Date(a.added_at) - new Date(b.added_at));
  
        const userTotalQty = userItems.reduce((sum, item) => sum + item.quantity, 0);
        const userDiscountSets = Math.floor(userTotalQty / buyQuantity);
        const userDiscountedItems = userDiscountSets * buyQuantity;
  
        let userProcessedQty = 0;
        userItems.forEach((item, index) => {
          const itemStartPos = userProcessedQty;
          const itemEndPos = userProcessedQty + item.quantity;
          const originalPrice = parseFloat(item.unit_price);
  
          if (itemStartPos >= userDiscountedItems) {
            item.discounted_unit_price = originalPrice;
            remainingItems.push(item);
          } else if (itemEndPos <= userDiscountedItems) {
            item.discounted_unit_price = totalPayAmount / buyQuantity;
            processedItems.push(item);
          } else {
            const discountedQty = userDiscountedItems - itemStartPos;
            const regularQty = item.quantity - discountedQty;
            const discountedUnitPrice = totalPayAmount / buyQuantity;
            const totalCost = (discountedQty * discountedUnitPrice) + (regularQty * originalPrice);
            item.discounted_unit_price = totalCost / item.quantity;
            processedItems.push(item);
          }
  
          userProcessedQty += item.quantity;
        });
      });
  
      if (remainingItems.length > 0) {
        remainingItems.sort((a, b) => new Date(a.added_at) - new Date(b.added_at));
        const remainingTotalQty = remainingItems.reduce((sum, item) => sum + item.quantity, 0);
        const sharedDiscountSets = Math.floor(remainingTotalQty / buyQuantity);
        const sharedDiscountedItems = sharedDiscountSets * buyQuantity;
  
        let sharedProcessedQty = 0;
        remainingItems.forEach((item, index) => {
          const itemStartPos = sharedProcessedQty;
          const itemEndPos = sharedProcessedQty + item.quantity;
          const originalPrice = parseFloat(item.unit_price);
  
          if (itemStartPos >= sharedDiscountedItems) {
            item.discounted_unit_price = originalPrice;
          } else if (itemEndPos <= sharedDiscountedItems) {
            item.discounted_unit_price = totalPayAmount / buyQuantity;
          } else {
            const discountedQty = sharedDiscountedItems - itemStartPos;
            const regularQty = item.quantity - discountedQty;
            const discountedUnitPrice = totalPayAmount / buyQuantity;
            const totalCost = (discountedQty * discountedUnitPrice) + (regularQty * originalPrice);
            item.discounted_unit_price = totalCost / item.quantity;
          }
  
          sharedProcessedQty += item.quantity;
        });
      }
    });
  
    return cartItems;
  }
  