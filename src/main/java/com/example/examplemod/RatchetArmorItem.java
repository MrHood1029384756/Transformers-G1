package com.example.examplemod;

import net.minecraft.world.item.ArmorItem;

public class RatchetArmorItem extends ArmorItem {
    public RatchetArmorItem(Type type, Properties properties) {
        super(TransformerRegistry.ENERGON_ARMOR_MATERIAL_HOLDER, type, properties);
    }
}
