package com.example.examplemod.client;

import com.example.examplemod.CombatStance;
import com.example.examplemod.RatchetArmorItem;
import com.example.examplemod.TransformersG1Mod;
import com.example.examplemod.TransformerRegistry;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.component.DataComponents;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.CustomData;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RenderHandEvent;
import software.bernie.geckolib.animatable.GeoAnimatable;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.model.GeoModel;
import software.bernie.geckolib.renderer.GeoRenderer;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

@EventBusSubscriber(modid = TransformersG1Mod.MODID, value = Dist.CLIENT)
public final class FirstPersonArms {
    private static final Map<String, FpArmsModel> MODELS = new ConcurrentHashMap<>();
    private static final GeoRenderer<PlayerRatchetAnimatable> RENDERER = new RatchetPlayerGeoRenderer();

    private FirstPersonArms() {
    }

    @SubscribeEvent
    public static void onRenderHand(RenderHandEvent event) {
        LocalPlayer player = Minecraft.getInstance().player;
        if (player == null) {
            return;
        }
        ItemStack chest = player.getItemBySlot(EquipmentSlot.CHEST);
        if (!(chest.getItem() instanceof RatchetArmorItem)) {
            return;
        }
        CompoundTag tag = readTag(chest);
        String transformerName = tag.getString("Transformer");
        if (!TransformerRegistry.TRANSFORMERS.containsKey(transformerName)) {
            return;
        }
        int form = tag.getInt("Form");
        if ("optimus_prime".equals(transformerName) && form == 0) {
            return;
        }
        if (form == 1) {
            event.setCanceled(true);
            return;
        }
        if (form != 0 || !event.getItemStack().isEmpty()) {
            return;
        }
        event.setCanceled(true);
        renderArm(event, player, tag);
    }

    private static void renderArm(RenderHandEvent event, LocalPlayer player, CompoundTag tag) {
        String transformer = tag.getString("Transformer");
        HumanoidArm arm = event.getHand() == InteractionHand.MAIN_HAND
                ? player.getMainArm()
                : player.getMainArm().getOpposite();
        boolean right = arm != HumanoidArm.LEFT;
        float side = right ? 1.0F : -1.0F;
        float swing = event.getSwingProgress();
        float equip = event.getEquipProgress();
        float partialTick = event.getPartialTick();

        PoseStack pose = event.getPoseStack();
        MultiBufferSource buffer = event.getMultiBufferSource();
        int light = event.getPackedLight();

        pose.pushPose();
        float f1 = Mth.sqrt(swing);
        float f2 = -0.3F * Mth.sin(f1 * (float) Math.PI);
        float f3 = 0.4F * Mth.sin(f1 * (float) (Math.PI * 2));
        float f4 = -0.4F * Mth.sin(swing * (float) Math.PI);
        pose.translate(side * (f2 + 0.56F), f3 - 0.66F + equip * -0.6F, f4 - 0.82F);
        pose.mulPose(Axis.YP.rotationDegrees(side * 45.0F));
        float f5 = Mth.sin(swing * swing * (float) Math.PI);
        float f6 = Mth.sin(f1 * (float) Math.PI);
        pose.mulPose(Axis.YP.rotationDegrees(side * f6 * 70.0F));
        pose.mulPose(Axis.ZP.rotationDegrees(side * f5 * -20.0F));

        pose.mulPose(Axis.ZP.rotationDegrees(side * -35.0F));
        pose.mulPose(Axis.XP.rotationDegrees(30.0F));

        CombatStance stance = readStance(tag);
        if (stance == CombatStance.RANGED) {
            pose.mulPose(Axis.XP.rotationDegrees(player.getViewXRot(partialTick) * 0.5F));
        }
        float bob = Mth.sin(player.getAttackAnim(partialTick) * (float) Math.PI) * 0.03F;
        pose.translate(side * 0.05F, -0.05F + bob, 0.0F);

        pose.scale(-1.0F, -1.0F, 1.0F);
        float scale = TransformerRegistry.fpArmScale(transformer);
        pose.scale(scale, scale, scale);

        FpArmsModel model = MODELS.computeIfAbsent(transformer, FpArmsModel::new);
        BakedGeoModel baked = model.getBakedModel(
                TransformersG1Mod.id("geo/fp_arms_" + transformer + ".geo.json"));
        RenderType renderType = RenderType.entityTranslucent(
                TransformersG1Mod.id("textures/entity/" + transformer + ".png"));
        String boneName = right ? "right_arm" : "left_arm";
        baked.getBone(boneName).ifPresent(bone -> {
            bone.setHidden(false);
            baked.getBone(right ? "left_arm" : "right_arm").ifPresent(other -> other.setHidden(true));
        });
        PlayerRatchetAnimatable animatable = PlayerRatchetAnimatable.get(player.getUUID());
        RENDERER.reRender(baked, pose, buffer, animatable, renderType, null,
                partialTick, light, OverlayTexture.NO_OVERLAY, 0xFFFFFFFF);
        baked.getBone("right_arm").ifPresent(bone -> bone.setHidden(false));
        baked.getBone("left_arm").ifPresent(bone -> bone.setHidden(false));
        pose.popPose();
    }

    private static CombatStance readStance(CompoundTag tag) {
        int ordinal = tag.getInt("Stance");
        CombatStance[] values = CombatStance.values();
        return ordinal >= 0 && ordinal < values.length ? values[ordinal] : CombatStance.NONE;
    }

    private static CompoundTag readTag(ItemStack chest) {
        CustomData data = chest.get(DataComponents.CUSTOM_DATA);
        if (data == null) {
            return new CompoundTag();
        }
        return data.copyTag();
    }

    public static class FpArmsModel extends GeoModel<PlayerRatchetAnimatable> {
        private final String transformer;

        public FpArmsModel(String transformer) {
            this.transformer = transformer;
        }

        @Override
        public net.minecraft.resources.ResourceLocation getModelResource(PlayerRatchetAnimatable animatable) {
            return TransformersG1Mod.id("geo/fp_arms_" + this.transformer + ".geo.json");
        }

        @Override
        public net.minecraft.resources.ResourceLocation getTextureResource(PlayerRatchetAnimatable animatable) {
            return TransformersG1Mod.id("textures/entity/" + this.transformer + ".png");
        }

        @Override
        public net.minecraft.resources.ResourceLocation getAnimationResource(PlayerRatchetAnimatable animatable) {
            return TransformersG1Mod.id("animations/fp_arms.animation.json");
        }
    }
}
