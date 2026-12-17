package com.example.examplemod.client;

import com.example.examplemod.CombatStance;
import com.example.examplemod.RatchetArmorItem;
import com.example.examplemod.TransformerRegistry;
import com.example.examplemod.TransformersG1Mod;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.core.component.DataComponents;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.CustomData;
import software.bernie.geckolib.animation.AnimationState;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.cache.object.GeoBone;
import software.bernie.geckolib.util.RenderUtil;

public class RatchetPlayerLayer extends RenderLayer<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> {
    private final RatchetPlayerGeoRenderer renderer = new RatchetPlayerGeoRenderer();

    public RatchetPlayerLayer(RenderLayerParent<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> parent) {
        super(parent);
    }

    @Override
    public void render(PoseStack poseStack, MultiBufferSource bufferSource, int packedLight,
                       AbstractClientPlayer player, float limbSwing, float limbSwingAmount,
                       float partialTick, float ageInTicks, float netHeadYaw, float headPitch) {
        if (player == net.minecraft.client.Minecraft.getInstance().player
                && net.minecraft.client.Minecraft.getInstance().options.getCameraType().isFirstPerson()) {
            return;
        }
        if (player.isInvisible()) {
            return;
        }
        net.minecraft.client.Camera camera = net.minecraft.client.Minecraft.getInstance().gameRenderer.getMainCamera();
        if (player.distanceToSqr(camera.getPosition()) > 128.0D * 128.0D) {
            return;
        }
        ItemStack chest = player.getItemBySlot(EquipmentSlot.CHEST);
        if (!(chest.getItem() instanceof RatchetArmorItem)) {
            return;
        }
        CompoundTag tag = readTag(chest);
        int form = tag.getInt("Form");
        CombatStance stance = readStance(tag);
        boolean axe = tag.getBoolean("Axe");
        boolean trailer = tag.getBoolean("Trailer");
        String transformer = tag.getString("Transformer");
        PlayerRatchetAnimatable animatable = PlayerRatchetAnimatable.get(player.getUUID());
        if (animatable.lastSyncedForm() != form) {
            animatable.updateForm(form);
        }
        animatable.updateTransformer(transformer);
        animatable.updateCombat(stance.ordinal(), axe);

        BakedGeoModel baked = this.renderer.getGeoModel().getBakedModel(
                this.renderer.getGeoModel().getModelResource(animatable));
        AnimationState<PlayerRatchetAnimatable> animState =
                new AnimationState<>(animatable, limbSwing, limbSwingAmount, partialTick, limbSwingAmount > 0.1F);
        this.renderer.getGeoModel().handleAnimations(animatable, 0L, animState, partialTick);

        boolean optimus = "optimus_prime".equals(transformer);
        boolean megatron = "megatron".equals(transformer);

        if (stance == CombatStance.RANGED && form == 0) {
            baked.getBone("head").ifPresent(head ->
                    head.setRotX(headPitch * Mth.DEG_TO_RAD));
            baked.getBone("right_forearm").ifPresent(forearm ->
                    forearm.setRotX(forearm.getRotX() + headPitch * Mth.DEG_TO_RAD));
        }

        if (megatron && form == 1) {
            animatable.updateTrailer(player.yBodyRot, player.getX(), player.getZ());
            baked.getBone("turret").ifPresent(turret ->
                    turret.setRotY(netHeadYaw * Mth.DEG_TO_RAD));
            baked.getBone("turret_barrel").ifPresent(barrel ->
                    barrel.setRotX(headPitch * Mth.DEG_TO_RAD));
            for (String wheel : new String[]{"tread_right_front", "tread_right_rear",
                    "tread_left_front", "tread_left_rear"}) {
                baked.getBone(wheel).ifPresent(bone -> bone.setRotX((float) animatable.wheelAngle()));
            }
        }

        if (optimus && form == 1) {
            animatable.updateTrailer(player.yBodyRot, player.getX(), player.getZ());
            for (String wheel : new String[]{"wheel_front_right", "wheel_front_left",
                    "wheel_mid_right", "wheel_mid_left", "wheel_rear_right", "wheel_rear_left"}) {
                baked.getBone(wheel).ifPresent(bone -> bone.setRotX((float) animatable.wheelAngle()));
            }
        }

        net.minecraft.client.player.AbstractClientPlayer carrier =
                form == 1 && player.getVehicle() instanceof net.minecraft.client.player.AbstractClientPlayer c
                        ? c
                        : null;

        poseStack.pushPose();
        applyGeoOrientation(poseStack);
        if (carrier != null) {
            Vec3 desired = carriedOffset(carrier);
            Vec3 delta = desired.subtract(player.position());
            poseStack.translate(delta.x, delta.y, delta.z);
            float relativeYaw = Mth.wrapDegrees(carrier.yBodyRot - player.yBodyRot);
            poseStack.mulPose(com.mojang.math.Axis.YP.rotationDegrees(-relativeYaw));
        }
        this.renderer.render(baked, poseStack, bufferSource, animatable, partialTick, packedLight);

        if (form == 0) {
            DamageDecals.renderDecals(this.renderer, baked, poseStack, bufferSource, animatable,
                    partialTick, packedLight, player.getUUID(), transformer);
        }
        renderEmissive(poseStack, bufferSource, baked, animatable, partialTick, packedLight,
                transformer, form);
        poseStack.popPose();

        ItemStack mainHand = player.getMainHandItem();
        if (form == 0 && !mainHand.isEmpty()) {
            GeoBone hand = baked.getBone("right_forearm").orElse(null);
            if (hand != null) {
                poseStack.pushPose();
                applyGeoOrientation(poseStack);
                prepBoneMatrix(poseStack, hand);
                poseStack.translate(0.05D, -0.5D, -0.2D);
                poseStack.scale(2.0F, 2.0F, 2.0F);
                net.minecraft.client.Minecraft.getInstance().getItemRenderer().renderStatic(
                        player, mainHand, net.minecraft.world.item.ItemDisplayContext.THIRD_PERSON_RIGHT_HAND,
                        false, poseStack, bufferSource, player.level(), packedLight,
                        net.minecraft.client.renderer.texture.OverlayTexture.NO_OVERLAY,
                        player.getId());
                poseStack.popPose();
            }
        }

        if (optimus && form == 0 && axe) {
            renderAxe(poseStack, bufferSource, packedLight, partialTick, baked, animatable);
        }
        if (optimus && form == 1 && trailer) {
            renderTrailer(poseStack, bufferSource, packedLight, partialTick, player, animatable);
        }
    }

    private void renderEmissive(PoseStack poseStack, MultiBufferSource bufferSource, BakedGeoModel baked,
                                PlayerRatchetAnimatable animatable, float partialTick, int packedLight,
                                String transformer, int form) {
        String path = "textures/entity/" + transformer + (form == 1 ? "_vehicle" : "") + "_emissive.png";
        RenderType eyes = RenderType.eyes(TransformersG1Mod.id(path));
        this.renderer.reRender(baked, poseStack, bufferSource, animatable, eyes, null,
                partialTick, packedLight, OverlayTexture.NO_OVERLAY, 0xFFFFFFFF);
    }

    private static Vec3 carriedOffset(net.minecraft.client.player.AbstractClientPlayer carrier) {
        ItemStack carrierChest = carrier.getItemBySlot(EquipmentSlot.CHEST);
        boolean carrierMorphed = carrierChest.getItem() instanceof RatchetArmorItem
                && readTag(carrierChest).getInt("Form") == 0;
        float yaw = carrier.yBodyRot * ((float) Math.PI / 180F);
        Vec3 forward = new Vec3(-Math.sin(yaw), 0.0D, Math.cos(yaw));
        Vec3 right = new Vec3(-Math.cos(yaw), 0.0D, -Math.sin(yaw));
        if (carrierMorphed) {
            String transformer = readTag(carrierChest).getString("Transformer");
            double up = TransformerRegistry.playerEyeHeight(transformer, 0) * 0.88D;
            double side = TransformerRegistry.playerWidth(transformer, 0) * 0.55D;
            return carrier.position().add(right.scale(side)).add(0.0D, up, 0.0D);
        }
        return carrier.position()
                .add(right.scale(0.35D))
                .add(forward.scale(-0.25D))
                .add(0.0D, 1.05D, 0.0D);
    }

    private void renderAxe(PoseStack poseStack, MultiBufferSource bufferSource, int packedLight,
                           float partialTick, BakedGeoModel baked, PlayerRatchetAnimatable animatable) {
        GeoBone hand = baked.getBone("right_forearm").orElse(null);
        if (hand == null) {
            return;
        }
        BakedGeoModel axe = this.renderer.getGeoModel().getBakedModel(
                TransformersG1Mod.id("geo/energon_axe.geo.json"));
        RenderType renderType = RenderType.entityTranslucent(TransformersG1Mod.id("textures/entity/energon_axe.png"));
        poseStack.pushPose();
        applyGeoOrientation(poseStack);
        prepBoneMatrix(poseStack, hand);
        poseStack.translate(0.1D, -0.6875D, 0.1D);
        this.renderer.reRender(axe, poseStack, bufferSource, animatable, renderType, null,
                partialTick, packedLight, OverlayTexture.NO_OVERLAY, 0xFFFFFFFF);
        poseStack.popPose();
    }

    private void renderTrailer(PoseStack poseStack, MultiBufferSource bufferSource, int packedLight,
                               float partialTick, AbstractClientPlayer player,
                               PlayerRatchetAnimatable animatable) {
        animatable.updateTrailer(player.yBodyRot, player.getX(), player.getZ());
        BakedGeoModel trailer = this.renderer.getGeoModel().getBakedModel(
                TransformersG1Mod.id("geo/trailer.geo.json"));
        for (String wheel : new String[]{"trailer_wheel_front_right", "trailer_wheel_front_left",
                "trailer_wheel_rear_right", "trailer_wheel_rear_left"}) {
            trailer.getBone(wheel).ifPresent(bone -> bone.setRotX((float) animatable.wheelAngle()));
        }
        RenderType renderType = this.renderer.getGeoModel().getRenderType(animatable,
                TransformersG1Mod.id("textures/entity/trailer.png"));
        float relativeYaw = Mth.wrapDegrees(animatable.trailerYaw() - player.yBodyRot);
        poseStack.pushPose();
        applyGeoOrientation(poseStack);
        poseStack.mulPose(com.mojang.math.Axis.YP.rotationDegrees(-relativeYaw));
        poseStack.translate(0.0D, 0.0D, 4.6D);
        this.renderer.reRender(trailer, poseStack, bufferSource, animatable, renderType, null,
                partialTick, packedLight, OverlayTexture.NO_OVERLAY, 0xFFFFFFFF);
        poseStack.popPose();
    }

    private static void applyGeoOrientation(PoseStack poseStack) {
        poseStack.translate(0.0D, 1.501D, 0.0D);
        poseStack.scale(-1.0F, -1.0F, 1.0F);
    }

    private void prepBoneMatrix(PoseStack poseStack, GeoBone bone) {
        GeoBone parent = bone.getParent();
        if (parent != null) {
            prepBoneMatrix(poseStack, parent);
        }
        RenderUtil.prepMatrixForBone(poseStack, bone);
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
}
