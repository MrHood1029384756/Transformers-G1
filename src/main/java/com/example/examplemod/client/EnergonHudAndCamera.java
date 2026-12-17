package com.example.examplemod.client;

import com.example.examplemod.ModAttachmentsAndNetwork;
import com.example.examplemod.TransformerActionHandler;
import com.example.examplemod.TransformersG1Mod;
import com.example.examplemod.TransformerRegistry;
import com.mojang.blaze3d.systems.RenderSystem;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.Util;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RegisterGuiLayersEvent;
import net.neoforged.neoforge.client.event.RenderPlayerEvent;
import net.neoforged.neoforge.client.event.ViewportEvent;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;

@EventBusSubscriber(modid = TransformersG1Mod.MODID, value = Dist.CLIENT)
public final class EnergonHudAndCamera {
    private static boolean hadChestArmor = false;
    private static int lastArmorForm = -1;
    private static String lastArmorTransformer = null;

    private EnergonHudAndCamera() {
    }

    public static final class ClientState {
        private static volatile float energon = TransformerActionHandler.ENERGON_MAX;
        private static volatile int form = 0;
        private static volatile int stance = 0;
        private static volatile boolean axeActive = false;
        private static volatile long transformEnd;

        private ClientState() {
        }

        public static void set(float energonValue, int formValue, int stanceValue, boolean axeValue) {
            energon = energonValue;
            form = formValue;
            stance = stanceValue;
            axeActive = axeValue;
        }

        public static void refreshPlayerDimensions() {
            net.minecraft.client.player.LocalPlayer player = Minecraft.getInstance().player;
            if (player != null && player.isAddedToLevel()) {
                player.refreshDimensions();
            }
        }

        public static float energon() {
            return energon;
        }

        public static int form() {
            return form;
        }

        public static int stance() {
            return stance;
        }

        public static boolean axeActive() {
            return axeActive;
        }

        public static void markTransform(long durationMillis) {
            transformEnd = Util.getMillis() + durationMillis;
        }

        public static long transformRemaining() {
            long left = transformEnd - Util.getMillis();
            return Math.max(0L, left);
        }
    }

    @SubscribeEvent
    public static void onRegisterGuiLayers(RegisterGuiLayersEvent event) {
        event.registerAboveAll(EnergonHudAndCamera.hudId("energon_bar"),
                EnergonHudAndCamera::renderEnergonBar);
    }

    private static void renderEnergonBar(GuiGraphics guiGraphics, DeltaTracker deltaTracker) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.options.hideGui) {
            return;
        }
        if (!(mc.player.getItemBySlot(net.minecraft.world.entity.EquipmentSlot.CHEST)
                .getItem() instanceof com.example.examplemod.RatchetArmorItem)) {
            return;
        }
        int x = 6;
        int y = 6;
        RenderSystem.enableBlend();
        guiGraphics.fill(x, y, x + 62, y + 8, 0x90101420);
        float ratio = ClientState.energon() / TransformerActionHandler.ENERGON_MAX;
        int width = Math.round(60 * Math.clamp(ratio, 0.0F, 1.0F));
        int color = width > 30 ? 0xFF8A3CF0 : (width > 10 ? 0xFFE0A020 : 0xFFE03040);
        guiGraphics.fill(x + 1, y + 1, x + 1 + width, y + 7, color);
        guiGraphics.drawString(mc.font,
                Component.translatable("hud.transformers_g1.energon", Math.round(ClientState.energon())),
                x, y + 10, 0xFFE4D0FF, true);
        RenderSystem.disableBlend();
    }

    @SubscribeEvent
    public static void onClientTick(ClientTickEvent.Post event) {
        while (ModKeyBindings.KEY_TRANSFORM.consumeClick()) {
            ClientState.markTransform(1400L);
            net.neoforged.neoforge.network.PacketDistributor.sendToServer(
                    ModAttachmentsAndNetwork.TransformPayload.TOGGLE);
        }
        while (ModKeyBindings.KEY_MELEE_STANCE.consumeClick()) {
            net.neoforged.neoforge.network.PacketDistributor.sendToServer(
                    new ModAttachmentsAndNetwork.StancePayload(0));
        }
        while (ModKeyBindings.KEY_RANGED_STANCE.consumeClick()) {
            net.neoforged.neoforge.network.PacketDistributor.sendToServer(
                    new ModAttachmentsAndNetwork.StancePayload(1));
        }
        while (ModKeyBindings.KEY_WEAPON_TOGGLE.consumeClick()) {
            net.neoforged.neoforge.network.PacketDistributor.sendToServer(
                    new ModAttachmentsAndNetwork.StancePayload(2));
        }
        while (ModKeyBindings.KEY_MUSIC.consumeClick()) {
            net.neoforged.neoforge.network.PacketDistributor.sendToServer(
                    new ModAttachmentsAndNetwork.MusicActionPayload(0, ""));
        }
        net.minecraft.client.player.LocalPlayer player = Minecraft.getInstance().player;
        if (player != null && player.isAddedToLevel()) {
            net.minecraft.world.item.ItemStack chest =
                    player.getItemBySlot(net.minecraft.world.entity.EquipmentSlot.CHEST);
            boolean hasArmor = chest.getItem() instanceof com.example.examplemod.RatchetArmorItem;
            if (hasArmor != hadChestArmor) {
                hadChestArmor = hasArmor;
                player.refreshDimensions();
            } else if (hasArmor) {
                net.minecraft.nbt.CompoundTag tag = chest.getOrDefault(
                        net.minecraft.core.component.DataComponents.CUSTOM_DATA,
                        net.minecraft.world.item.component.CustomData.EMPTY).copyTag();
                int formTag = tag.getInt("Form");
                String transformerTag = tag.getString("Transformer");
                if (formTag != lastArmorForm
                        || !java.util.Objects.equals(transformerTag, lastArmorTransformer)) {
                    lastArmorForm = formTag;
                    lastArmorTransformer = transformerTag;
                    player.refreshDimensions();
                }
            }
        }
    }

    @SubscribeEvent
    public static void onCameraAngles(ViewportEvent.ComputeCameraAngles event) {
        long remaining = ClientState.transformRemaining();
        if (remaining > 0L) {
            float phase = 1.0F - remaining / 1400.0F;
            event.setRoll((float) Math.sin(phase * Math.PI) * 6.0F);
        }
    }

    @SubscribeEvent
    public static void onRegisterRenderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(TransformerRegistry.RATCHET_ENTITY.get(), CraftformersModelRenderer::new);
        event.registerEntityRenderer(TransformerRegistry.LASER_BOLT.get(), LaserBoltRenderer::new);
        event.registerEntityRenderer(TransformerRegistry.MED_STATION.get(), MedStationRenderer::new);
    }

    @SubscribeEvent
    public static void onRegisterClientExtensions(net.neoforged.neoforge.client.extensions.common.RegisterClientExtensionsEvent event) {
        event.registerItem(new net.neoforged.neoforge.client.extensions.common.IClientItemExtensions() {
            @Override
            public net.minecraft.client.renderer.BlockEntityWithoutLevelRenderer getCustomRenderer() {
                return new software.bernie.geckolib.renderer.GeoItemRenderer<>(new BlasterGeoModel());
            }
        }, TransformerRegistry.ION_BLASTER.get());
        event.registerItem(new net.neoforged.neoforge.client.extensions.common.IClientItemExtensions() {
            @Override
            public net.minecraft.client.renderer.BlockEntityWithoutLevelRenderer getCustomRenderer() {
                return new software.bernie.geckolib.renderer.GeoItemRenderer<>(new BlasterGeoModel());
            }
        }, TransformerRegistry.RATCHET_BLASTER.get());
    }

    public static class BlasterGeoModel extends software.bernie.geckolib.model.GeoModel<com.example.examplemod.BlasterItem> {
        @Override
        public net.minecraft.resources.ResourceLocation getModelResource(com.example.examplemod.BlasterItem animatable) {
            return com.example.examplemod.TransformersG1Mod.id("geo/" + animatable.modelName() + ".geo.json");
        }

        @Override
        public net.minecraft.resources.ResourceLocation getTextureResource(com.example.examplemod.BlasterItem animatable) {
            return com.example.examplemod.TransformersG1Mod.id("textures/item/" + animatable.modelName() + ".png");
        }

        @Override
        public net.minecraft.resources.ResourceLocation getAnimationResource(com.example.examplemod.BlasterItem animatable) {
            return com.example.examplemod.TransformersG1Mod.id("animations/" + animatable.modelName() + ".animation.json");
        }
    }

    @SubscribeEvent
    public static void onAddLayers(EntityRenderersEvent.AddLayers event) {
        for (net.minecraft.client.resources.PlayerSkin.Model skin : event.getSkins()) {
            if (event.getSkin(skin) instanceof net.minecraft.client.renderer.entity.player.PlayerRenderer playerRenderer) {
                playerRenderer.addLayer(new RatchetPlayerLayer(playerRenderer));
            }
        }
    }

    @SubscribeEvent
    public static void onRenderPlayerPre(RenderPlayerEvent.Pre event) {
        if (!(event.getEntity().getItemBySlot(net.minecraft.world.entity.EquipmentSlot.CHEST).getItem()
                instanceof com.example.examplemod.RatchetArmorItem)) {
            return;
        }
        event.getRenderer().getModel().setAllVisible(false);
    }

    @SubscribeEvent
    public static void onRenderPlayerPost(RenderPlayerEvent.Post event) {
        if (!(event.getEntity().getItemBySlot(net.minecraft.world.entity.EquipmentSlot.CHEST).getItem()
                instanceof com.example.examplemod.RatchetArmorItem)) {
            return;
        }
        event.getRenderer().getModel().setAllVisible(true);
    }

    private static net.minecraft.resources.ResourceLocation hudId(String path) {
        return net.minecraft.resources.ResourceLocation.fromNamespaceAndPath(TransformersG1Mod.MODID, path);
    }
}
