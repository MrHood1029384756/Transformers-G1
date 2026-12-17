package com.g1transformers.mod.client;

import com.g1transformers.mod.G1TransformersMod;
import com.g1transformers.mod.ModNetwork;
import com.g1transformers.mod.TransformerCharacter;
import com.g1transformers.mod.TransformerData;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.HumanoidArm;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderHandEvent;
import net.neoforged.neoforge.client.event.RenderPlayerEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import software.bernie.geckolib.animation.AnimationState;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.cache.object.GeoBone;

@EventBusSubscriber(modid = G1TransformersMod.MODID, value = Dist.CLIENT)
public final class ClientEvents {
    private static final PlayerTransformerRenderer RENDERER = new PlayerTransformerRenderer();
    private static boolean lastBoostState;

    @SubscribeEvent
    public static void onClientTick(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer player = mc.player;
        if (player == null) {
            lastBoostState = false;
            return;
        }
        while (ModKeys.TRANSFORM.consumeClick()) {
            PacketDistributor.sendToServer(ModNetwork.TransformTogglePayload.INSTANCE);
        }
        while (ModKeys.CYCLE_CHARACTER.consumeClick()) {
            PacketDistributor.sendToServer(ModNetwork.CycleCharacterPayload.INSTANCE);
        }
        boolean boost = ModKeys.BOOST.isDown();
        if (boost != lastBoostState) {
            lastBoostState = boost;
            PacketDistributor.sendToServer(new ModNetwork.BoostPayload(boost));
        }
    }

    @SubscribeEvent
    public static void onRenderPlayer(RenderPlayerEvent.Pre event) {
        if (!(event.getEntity() instanceof AbstractClientPlayer player)) {
            return;
        }
        TransformerData data = ClientState.get(player.getUUID());
        if (!data.character().isTransformer()) {
            return;
        }
        event.setCanceled(true);
        renderTransformer(player, data, event.getPartialTick(), event.getPoseStack(),
                event.getMultiBufferSource(), event.getPackedLight());
    }

    private static void renderTransformer(AbstractClientPlayer player, TransformerData data, float partialTick,
                                          PoseStack poseStack, MultiBufferSource bufferSource, int packedLight) {
        PlayerTransformerAnimatable animatable = PlayerTransformerAnimatable.get(player.getUUID());
        animatable.syncState(data.character().ordinal(), data.isVehicle());
        float limbSwing = player.walkAnimation.position(partialTick);
        float limbSwingAmount = player.walkAnimation.speed(partialTick);
        boolean moving = limbSwingAmount > 0.01F;
        if (animatable.isVehicle()) {
            animatable.updateWheelAngle(player.getX(), player.getZ());
        }

        BakedGeoModel baked = RENDERER.getGeoModel().getBakedModel(PlayerTransformerModel.GEO);
        AnimationState<PlayerTransformerAnimatable> state =
                new AnimationState<>(animatable, limbSwing, limbSwingAmount, partialTick, moving);
        RENDERER.getGeoModel().handleAnimations(animatable, 0L, state, partialTick);
        applyBoneState(baked, animatable, data.character(), player, partialTick);

        poseStack.pushPose();
        poseStack.mulPose(Axis.YP.rotationDegrees(180.0F - Mth.rotLerp(partialTick, player.yBodyRotO, player.yBodyRot)));
        poseStack.translate(0.0D, 1.501D, 0.0D);
        poseStack.scale(-1.0F, -1.0F, 1.0F);
        poseStack.scale(0.9F, 0.9F, 0.9F);
        RENDERER.render(baked, poseStack, bufferSource, animatable, partialTick, packedLight);
        poseStack.popPose();
    }

    private static void applyBoneState(BakedGeoModel baked, PlayerTransformerAnimatable animatable,
                                       TransformerCharacter character, AbstractClientPlayer player, float partialTick) {
        boolean vehicle = animatable.isVehicle();
        boolean isStarscream = character == TransformerCharacter.STARSCREAM;
        boolean groundVehicle = vehicle && !isStarscream;

        baked.getBone("alt_bumper").ifPresent(bone -> bone.setHidden(!groundVehicle));
        baked.getBone("alt_siren").ifPresent(bone ->
                bone.setHidden(!vehicle || character != TransformerCharacter.RATCHET));
        baked.getBone("seeker_nose").ifPresent(bone ->
                bone.setHidden(!vehicle || !isStarscream));
        baked.getBone("seeker_wings").ifPresent(bone -> bone.setHidden(!isStarscream));
        for (String wheel : new String[]{"front_wheel_left", "front_wheel_right",
                "rear_wheel_left", "rear_wheel_right"}) {
            baked.getBone(wheel).ifPresent(bone -> {
                bone.setHidden(!groundVehicle);
                if (groundVehicle) {
                    bone.setRotX((float) animatable.wheelAngle());
                }
            });
        }
        if (!vehicle) {
            float headPitch = Mth.lerp(partialTick, player.xRotO, player.getXRot());
            float headYaw = Mth.wrapDegrees(Mth.rotLerp(partialTick, player.yHeadRotO, player.yHeadRot)
                    - Mth.rotLerp(partialTick, player.yBodyRotO, player.yBodyRot));
            baked.getBone("head").ifPresent(head -> {
                head.setRotX(headPitch * Mth.DEG_TO_RAD);
                head.setRotY(headYaw * Mth.DEG_TO_RAD);
            });
        }
    }

    @SubscribeEvent
    public static void onRenderHand(RenderHandEvent event) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer player = mc.player;
        if (player == null) {
            return;
        }
        TransformerData data = ClientState.get(player.getUUID());
        if (!data.character().isTransformer()) {
            return;
        }
        if (data.isVehicle()) {
            event.setCanceled(true);
            return;
        }
        if (!event.getItemStack().isEmpty()) {
            return;
        }
        event.setCanceled(true);
        renderFirstPersonArm(event, player, data.character());
    }

    private static void renderFirstPersonArm(RenderHandEvent event, LocalPlayer player,
                                             TransformerCharacter character) {
        HumanoidArm arm = event.getHand() == InteractionHand.MAIN_HAND
                ? player.getMainArm()
                : player.getMainArm().getOpposite();
        boolean right = arm != HumanoidArm.LEFT;
        float side = right ? 1.0F : -1.0F;
        float swing = event.getSwingProgress();
        float equip = event.getEquipProgress();
        float partialTick = event.getPartialTick();

        PlayerTransformerAnimatable animatable = PlayerTransformerAnimatable.get(player.getUUID());
        BakedGeoModel baked = RENDERER.getGeoModel().getBakedModel(PlayerTransformerModel.GEO);
        AnimationState<PlayerTransformerAnimatable> state =
                new AnimationState<>(animatable, 0.0F, 0.0F, partialTick, false);
        RENDERER.getGeoModel().handleAnimations(animatable, 0L, state, partialTick);
        for (String boneName : new String[]{"right_arm", "left_arm"}) {
            baked.getBone(boneName).ifPresent(bone -> {
                bone.setRotX(0.0F);
                bone.setRotY(0.0F);
                bone.setRotZ(0.0F);
                bone.setHidden(boneName.equals(right ? "left_arm" : "right_arm"));
            });
        }

        PoseStack pose = event.getPoseStack();
        MultiBufferSource buffer = event.getMultiBufferSource();
        int light = event.getPackedLight();

        pose.pushPose();
        float f1 = Mth.sqrt(swing);
        float f2 = -0.3F * Mth.sin(f1 * (float) Math.PI);
        float f3 = 0.4F * Mth.sin(f1 * (float) (Math.PI * 2));
        float f4 = -0.4F * Mth.sin(swing * (float) Math.PI);
        pose.translate(side * (f2 + 0.56F), f3 - 0.62F + equip * -0.6F, f4 - 0.72F);
        pose.mulPose(Axis.YP.rotationDegrees(side * 45.0F));
        float f5 = Mth.sin(swing * swing * (float) Math.PI);
        float f6 = Mth.sin(f1 * (float) Math.PI);
        pose.mulPose(Axis.YP.rotationDegrees(side * f6 * 70.0F));
        pose.mulPose(Axis.ZP.rotationDegrees(side * f5 * -20.0F));
        pose.mulPose(Axis.ZP.rotationDegrees(side * -35.0F));
        pose.mulPose(Axis.XP.rotationDegrees(30.0F));
        pose.scale(-1.0F, -1.0F, 1.0F);

        RenderType renderType = RenderType.entityTranslucent(PlayerTransformerModel.textureFor(character));
        RENDERER.reRender(baked, pose, buffer, animatable, renderType, null,
                partialTick, light, OverlayTexture.NO_OVERLAY, 0xFFFFFFFF);
        pose.popPose();

        for (String boneName : new String[]{"right_arm", "left_arm"}) {
            baked.getBone(boneName).ifPresent(bone -> bone.setHidden(false));
        }
    }

    private ClientEvents() {
    }
}
