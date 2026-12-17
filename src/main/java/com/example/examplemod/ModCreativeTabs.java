package com.example.examplemod;

import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

public final class ModCreativeTabs {
    public static final DeferredRegister<CreativeModeTab> TABS =
            DeferredRegister.create(Registries.CREATIVE_MODE_TAB, TransformersG1Mod.MODID);

    public static final DeferredHolder<CreativeModeTab, CreativeModeTab> G1_TAB =
            TABS.register("transformers_g1_tab", () -> CreativeModeTab.builder()
                    .title(Component.translatable("itemGroup.transformers_g1"))
                    .icon(ModCreativeTabs::chargedCube)
                    .displayItems((parameters, output) -> {
                        output.accept(EnergonCubeBlockItem.withSips(
                                new ItemStack(TransformerRegistry.ENERGON_CUBE_ITEM.get()), 0));
                        output.accept(EnergonCubeBlockItem.withSips(
                                new ItemStack(TransformerRegistry.ENERGON_CUBE_ITEM.get()),
                                EnergonCubeBlockEntity.MAX_SIPS));
                        output.accept(TransformerRegistry.ENERGON_RATION.get());
                        for (DeferredItem<MorphItem> morph : TransformerRegistry.MORPH_ITEMS.values()) {
                            output.accept(morph.get());
                        }
                        output.accept(TransformerRegistry.ION_BLASTER.get());
                        output.accept(TransformerRegistry.RATCHET_BLASTER.get());
                        output.accept(TransformerRegistry.SOUNDWAVE_BLASTER.get());
                        output.accept(TransformerRegistry.MATRIX_OF_LEADERSHIP.get());
                        output.accept(TransformerRegistry.ENERGON_SOLDERING_IRON.get());
                        output.accept(TransformerRegistry.SOUNDWAVE_PLAYER_ITEM.get());
                        output.accept(TransformerRegistry.RATCHET_SPAWN_EGG.get());
                    })
                    .build());

    private ModCreativeTabs() {
    }

    private static ItemStack chargedCube() {
        return EnergonCubeBlockItem.withSips(
                new ItemStack(TransformerRegistry.ENERGON_CUBE_ITEM.get()),
                EnergonCubeBlockEntity.MAX_SIPS);
    }
}
