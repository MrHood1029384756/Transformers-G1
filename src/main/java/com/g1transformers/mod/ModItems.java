package com.g1transformers.mod;

import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

public final class ModItems {
    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(G1TransformersMod.MODID);
    public static final DeferredRegister<CreativeModeTab> TABS =
            DeferredRegister.create(Registries.CREATIVE_MODE_TAB, G1TransformersMod.MODID);

    public static final DeferredItem<Item> ENERGON_AXE = ITEMS.registerSimpleItem("energon_axe");
    public static final DeferredItem<Item> RATCHET_SCALPEL = ITEMS.registerSimpleItem("ratchet_scalpel");
    public static final DeferredItem<Item> NULL_BLADE = ITEMS.registerSimpleItem("null_blade");
    public static final DeferredItem<Item> OPTIMUS_BLASTER = ITEMS.registerSimpleItem("optimus_blaster");
    public static final DeferredItem<Item> RATCHET_TOOL = ITEMS.registerSimpleItem("ratchet_tool");
    public static final DeferredItem<Item> SOUNDWAVE_BLASTER = ITEMS.registerSimpleItem("soundwave_blaster");

    public static final DeferredHolder<CreativeModeTab, CreativeModeTab> TAB = TABS.register("main",
            () -> CreativeModeTab.builder()
                    .title(Component.translatable("itemGroup.g1transformers"))
                    .icon(() -> new ItemStack(ENERGON_AXE.get()))
                    .displayItems((parameters, output) -> {
                        output.accept(ENERGON_AXE.get());
                        output.accept(RATCHET_SCALPEL.get());
                        output.accept(NULL_BLADE.get());
                        output.accept(OPTIMUS_BLASTER.get());
                        output.accept(RATCHET_TOOL.get());
                        output.accept(SOUNDWAVE_BLASTER.get());
                    })
                    .build());

    private ModItems() {
    }
}
