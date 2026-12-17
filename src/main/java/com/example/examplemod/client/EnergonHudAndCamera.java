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
    private static double lastPosX = Double.NaN;
    private static double lastPosZ = Double.NaN;
    private static double speedKmh = 0.0D;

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
        event.registerAboveAll(EnergonHudAndCamera.hudId("speedometer"),
                EnergonHudAndCamera::renderSpeedometer);
        event.registerAboveAll(EnergonHudAndCamera.hudId("energon_cube_info"),
                EnergonHudAndCamera::renderEnergonCubeInfo);
    }

    private static void renderSpeedometer(GuiGraphics guiGraphics, DeltaTracker deltaTracker) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.options.hideGui || ClientState.form() != 1) {
            return;
        }
        if (!(mc.player.getItemBySlot(net.minecraft.world.entity.EquipmentSlot.CHEST)
                .getItem() instanceof com.example.examplemod.RatchetArmorItem)) {
            return;
        }
        int speed = (int) Math.round(speedKmh);
        String text = Component.translatable("hud.transformers_g1.speed", speed).getString();
        int textWidth = mc.font.width(text);
        int x = guiGraphics.guiWidth() / 2 - textWidth / 2 - 6;
        int y = guiGraphics.guiHeight() - 46;
        RenderSystem.enableBlend();
        guiGraphics.fill(x, y, x + textWidth + 12, y + 13, 0x90101420);
        int color = speed > 80 ? 0xFFE05040 : (speed > 40 ? 0xFFE0B020 : 0xFF7CE070);
        guiGraphics.drawString(mc.font, text, x + 6, y + 3, color, true);
        RenderSystem.disableBlend();
    }

    private static void renderEnergonCubeInfo(GuiGraphics guiGraphics, DeltaTracker deltaTracker) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.options.hideGui || mc.hitResult == null
                || !(mc.hitResult instanceof net.minecraft.world.phys.BlockHitResult hit)
                || !(mc.level.getBlockState(hit.getBlockPos())
                        .getBlock() instanceof com.example.examplemod.EnergonCubeBlock)) {
            return;
        }
        if (!(mc.level.getBlockEntity(hit.getBlockPos())
                instanceof com.example.examplemod.EnergonCubeBlockEntity cube)) {
            return;
        }
        Component text;
        if (cube.isProcessing()) {
            text = Component.translatable("hud.transformers_g1.cube_converting",
                    Math.round(cube.progress() * 100.0F));
        } else if (cube.getSips() > 0) {
            text = Component.translatable("hud.transformers_g1.cube_charged",
                    cube.getSips(), com.example.examplemod.EnergonCubeBlockEntity.MAX_SIPS);
        } else if (cube.getEnergy() > 0 || cube.getFluid() > 0 || cube.getCrystals() > 0) {
            text = Component.translatable("hud.transformers_g1.cube_loading");
        } else {
            return;
        }
        int x = guiGraphics.guiWidth() / 2 - mc.font.width(text) / 2;
        int y = guiGraphics.guiHeight() / 2 + 14;
        guiGraphics.drawString(mc.font, text, x, y, 0xFFE85CD6, true);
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
        int x = guiGraphics.guiWidth() / 2 + 91 - 62;
        int y = guiGraphics.guiHeight() - 39;
        RenderSystem.enableBlend();
        guiGraphics.fill(x, y, x + 62, y + 8, 0x90101420);
        float ratio = ClientState.energon() / TransformerActionHandler.ENERGON_MAX;
        int width = Math.round(60 * Math.clamp(ratio, 0.0F, 1.0F));
        int color = width > 30 ? 0xFF8A3CF0 : (width > 10 ? 0xFFE0A020 : 0xFFE03040);
        guiGraphics.fill(x + 1, y + 1, x + 1 + width, y + 7, color);
        guiGraphics.drawString(mc.font,
                Component.translatable("hud.transformers_g1.energon", Math.round(ClientState.energon())),
                x, y + 10, 0xFFE4D0FF, true);
        renderDamageStrip(guiGraphics, mc, x, y + 20);
        RenderSystem.disableBlend();
    }

    private static void renderDamageStrip(net.minecraft.client.gui.GuiGraphics guiGraphics, Minecraft mc, int x, int y) {
        int[] lv = DamageDecals.levels(mc.player.getUUID());
        boolean any = false;
        for (int i = 0; i < 12 && !any; i++) {
            any = lv[i] > 0;
        }
        if (!any) {
            return;
        }
        guiGraphics.fill(x - 1, y - 1, x + 65, y + 8, 0x90101420);
        for (int part = 0; part < 6; part++) {
            int level = Math.max(lv[part], lv[part + 6]);
            int color = switch (level) {
                case 1 -> 0xFFD8C830;
                case 2 -> 0xFFE08020;
                case 3 -> 0xFFE03030;
                default -> 0xFF3A5A3A;
            };
            guiGraphics.fill(x + part * 11, y, x + part * 11 + 9, y + 6, color);
        }
    }

    @SubscribeEvent
    public static void onHideFoodBar(net.neoforged.neoforge.client.event.RenderGuiLayerEvent.Pre event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null) {
            return;
        }
        if (mc.player.getItemBySlot(net.minecraft.world.entity.EquipmentSlot.CHEST).getItem()
                instanceof com.example.examplemod.RatchetArmorItem
                && net.neoforged.neoforge.client.gui.VanillaGuiLayers.FOOD_LEVEL.equals(event.getName())) {
            event.setCanceled(true);
        }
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
            String chestTransformer = readChestTransformer(Minecraft.getInstance().player);
            if ("soundwave".equals(chestTransformer) && ClientState.form() == 1) {
                boolean shift = net.minecraft.client.gui.screens.Screen.hasShiftDown();
                net.neoforged.neoforge.network.PacketDistributor.sendToServer(
                        new ModAttachmentsAndNetwork.MusicActionPayload(shift ? 3 : 2, ""));
            } else {
                net.neoforged.neoforge.network.PacketDistributor.sendToServer(
                        new ModAttachmentsAndNetwork.StancePayload(2));
            }
        }
        while (ModKeyBindings.KEY_MUSIC.consumeClick()) {
            net.neoforged.neoforge.network.PacketDistributor.sendToServer(
                    new ModAttachmentsAndNetwork.MusicActionPayload(0, ""));
        }
        net.minecraft.client.player.LocalPlayer player = Minecraft.getInstance().player;
        if (player != null && player.isAddedToLevel()) {
            if (lastPosX == Double.NaN || java.lang.Double.isNaN(lastPosX)) {
                lastPosX = player.getX();
                lastPosZ = player.getZ();
            } else {
                double dx = player.getX() - lastPosX;
                double dz = player.getZ() - lastPosZ;
                lastPosX = player.getX();
                lastPosZ = player.getZ();
                double blocksPerTick = Math.sqrt(dx * dx + dz * dz);
                double target = blocksPerTick * 72.0D;
                speedKmh += (target - speedKmh) * 0.25D;
                if (speedKmh < 0.05D) {
                    speedKmh = 0.0D;
                }
            }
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
        event.registerEntityRenderer(TransformerRegistry.SEAT_ENTITY.get(), SeatRenderer::new);
        event.registerBlockEntityRenderer(TransformerRegistry.ENERGON_CUBE_ENTITY.get(),
                context -> new EnergonCubeRenderers.BlockRenderer());
    }

    @SubscribeEvent
    public static void onRegisterClientExtensions(net.neoforged.neoforge.client.extensions.common.RegisterClientExtensionsEvent event) {
        event.registerItem(new net.neoforged.neoforge.client.extensions.common.IClientItemExtensions() {
            @Override
            public net.minecraft.client.renderer.BlockEntityWithoutLevelRenderer getCustomRenderer() {
                return new com.example.examplemod.client.BlasterGuiRenderer();
            }
        }, TransformerRegistry.ION_BLASTER.get());
        event.registerItem(new net.neoforged.neoforge.client.extensions.common.IClientItemExtensions() {
            @Override
            public net.minecraft.client.renderer.BlockEntityWithoutLevelRenderer getCustomRenderer() {
                return new com.example.examplemod.client.BlasterGuiRenderer();
            }
        }, TransformerRegistry.RATCHET_BLASTER.get());
        event.registerItem(new net.neoforged.neoforge.client.extensions.common.IClientItemExtensions() {
            @Override
            public net.minecraft.client.renderer.BlockEntityWithoutLevelRenderer getCustomRenderer() {
                return new com.example.examplemod.client.BlasterGuiRenderer();
            }
        }, TransformerRegistry.SOUNDWAVE_BLASTER.get());
        event.registerItem(new net.neoforged.neoforge.client.extensions.common.IClientItemExtensions() {
            @Override
            public net.minecraft.client.renderer.BlockEntityWithoutLevelRenderer getCustomRenderer() {
                return new EnergonCubeRenderers.ItemRenderer();
            }
        }, TransformerRegistry.ENERGON_CUBE_ITEM.get());
        event.registerItem(new net.neoforged.neoforge.client.extensions.common.IClientItemExtensions() {
            @Override
            public net.minecraft.client.renderer.BlockEntityWithoutLevelRenderer getCustomRenderer() {
                return new software.bernie.geckolib.renderer.GeoItemRenderer<>(new MatrixGeoModel());
            }
        }, TransformerRegistry.MATRIX_OF_LEADERSHIP.get());
    }

    public static class MatrixGeoModel extends software.bernie.geckolib.model.GeoModel<com.example.examplemod.MatrixOfLeadershipItem> {
        @Override
        public net.minecraft.resources.ResourceLocation getModelResource(com.example.examplemod.MatrixOfLeadershipItem animatable) {
            return com.example.examplemod.TransformersG1Mod.id("geo/matrix_of_leadership.geo.json");
        }

        @Override
        public net.minecraft.resources.ResourceLocation getTextureResource(com.example.examplemod.MatrixOfLeadershipItem animatable) {
            return com.example.examplemod.TransformersG1Mod.id("textures/item/matrix_of_leadership.png");
        }

        @Override
        public net.minecraft.resources.ResourceLocation getAnimationResource(com.example.examplemod.MatrixOfLeadershipItem animatable) {
            return com.example.examplemod.TransformersG1Mod.id("animations/matrix_of_leadership.animation.json");
        }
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

    private static String readChestTransformer(net.minecraft.client.player.LocalPlayer player) {
        if (player == null) {
            return "";
        }
        net.minecraft.world.item.ItemStack chest =
                player.getItemBySlot(net.minecraft.world.entity.EquipmentSlot.CHEST);
        if (!(chest.getItem() instanceof com.example.examplemod.RatchetArmorItem)) {
            return "";
        }
        return chest.getOrDefault(net.minecraft.core.component.DataComponents.CUSTOM_DATA,
                net.minecraft.world.item.component.CustomData.EMPTY).copyTag().getString("Transformer");
    }

    private static net.minecraft.resources.ResourceLocation hudId(String path) {
        return net.minecraft.resources.ResourceLocation.fromNamespaceAndPath(TransformersG1Mod.MODID, path);
    }
}
