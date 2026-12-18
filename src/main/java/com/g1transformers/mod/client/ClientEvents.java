package com.g1transformers.mod.client;

import com.g1transformers.mod.G1TransformersMod;
import com.g1transformers.mod.ModNetwork;
import com.g1transformers.mod.TransformerCharacter;
import com.g1transformers.mod.TransformerData;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.network.chat.Component;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.CalculateDetachedCameraDistanceEvent;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderHandEvent;
import net.neoforged.neoforge.client.event.RenderPlayerEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import software.bernie.geckolib.animation.AnimationState;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.cache.object.GeoBone;
import software.bernie.geckolib.util.RenderUtil;

@EventBusSubscriber(modid = G1TransformersMod.MODID, value = Dist.CLIENT)
public final class ClientEvents {
    private static final PlayerTransformerRenderer RENDERER = new PlayerTransformerRenderer();
    private static final float BASE_SCALE = 0.9F;
    private static boolean jetParked;
    private static int punchHand;
    private static int stepAssistCooldown;

    @SubscribeEvent
    public static void onClientTick(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer player = mc.player;
        if (player == null) {
            jetParked = false;
            return;
        }
        TransformerData data = ClientState.get(player.getId());
        boolean jet = data.character() == TransformerCharacter.STARSCREAM && data.isVehicle();
        if (!jet) {
            jetParked = false;
        }
        if (!data.character().isTransformer()) {
            return;
        }
        while (ModKeys.TRANSFORM.consumeClick()) {
            PacketDistributor.sendToServer(ModNetwork.TransformTogglePayload.INSTANCE);
        }
        while (ModKeys.MELEE.consumeClick()) {
            if (!data.isVehicle()) {
                int mode = data.combatMode() == TransformerData.COMBAT_MELEE
                        ? TransformerData.COMBAT_NONE : TransformerData.COMBAT_MELEE;
                PacketDistributor.sendToServer(new ModNetwork.CombatModePayload(mode));
                player.displayClientMessage(Component.translatable(mode == TransformerData.COMBAT_MELEE
                        ? "message.g1transformers.melee_on" : "message.g1transformers.combat_off"), true);
            }
        }
        while (ModKeys.RANGED.consumeClick()) {
            if (!data.isVehicle()) {
                int mode = data.combatMode() == TransformerData.COMBAT_RANGED
                        ? TransformerData.COMBAT_NONE : TransformerData.COMBAT_RANGED;
                PacketDistributor.sendToServer(new ModNetwork.CombatModePayload(mode));
                player.displayClientMessage(Component.translatable(mode == TransformerData.COMBAT_RANGED
                        ? "message.g1transformers.ranged_on" : "message.g1transformers.combat_off"), true);
            }
        }
        while (ModKeys.SPECIAL.consumeClick()) {
            PacketDistributor.sendToServer(ModNetwork.SpecialAbilityPayload.INSTANCE);
            if (data.character() == TransformerCharacter.SOUNDWAVE && !data.isVehicle()) {
                PlayerTransformerAnimatable.get(player.getUUID()).trigger("soundwave_eject_cassette");
            }
            if (jet) {
                jetParked = !jetParked;
                player.displayClientMessage(Component.translatable(jetParked
                        ? "message.g1transformers.park_on" : "message.g1transformers.park_off"), true);
            }
        }
        if (!data.isVehicle()) {
            PlayerTransformerAnimatable animatable = PlayerTransformerAnimatable.get(player.getUUID());
            if (data.combatMode() == TransformerData.COMBAT_MELEE) {
                while (mc.options.keyAttack.consumeClick()) {
                    PacketDistributor.sendToServer(new ModNetwork.MeleeAttackPayload(punchHand));
                    animatable.trigger(punchHand == 1 ? "robot_punch_left" : "robot_punch_right");
                    punchHand = 1 - punchHand;
                }
                while (mc.options.keyUse.consumeClick()) {
                    PacketDistributor.sendToServer(new ModNetwork.MeleeAttackPayload(punchHand));
                    animatable.trigger(punchHand == 1 ? "robot_punch_left" : "robot_punch_right");
                    punchHand = 1 - punchHand;
                }
            } else if (data.combatMode() == TransformerData.COMBAT_RANGED) {
                while (mc.options.keyAttack.consumeClick()) {
                    PacketDistributor.sendToServer(ModNetwork.RangedAttackPayload.INSTANCE);
                    animatable.trigger(data.character() == TransformerCharacter.SOUNDWAVE
                            ? "soundwave_shoot" : "robot_ranged_shoot");
                }
            }
        }
        if (jet) {
            if (jetParked) {
                player.setDeltaMovement(player.getDeltaMovement().multiply(0.5D, 0.0D, 0.5D));
            } else {
                Vec3 target = player.getLookAngle().scale(player.isSprinting() ? 1.1F : 0.55F);
                player.setDeltaMovement(player.getDeltaMovement().add(
                        target.subtract(player.getDeltaMovement()).scale(0.2D)));
            }
        } else if (data.isVehicle() && stepAssistCooldown > 0) {
            stepAssistCooldown--;
        }
        if (data.isVehicle() && !(jet && jetParked) && stepAssistCooldown <= 0
                && player.onGround() && player.horizontalCollision
                && (player.zza != 0.0F || player.xxa != 0.0F)) {
            player.setDeltaMovement(player.getDeltaMovement().x, 0.55D, player.getDeltaMovement().z);
            stepAssistCooldown = 8;
        }
    }

    @SubscribeEvent
    public static void onCameraDistance(CalculateDetachedCameraDistanceEvent event) {
        if (!(event.getCamera().getEntity() instanceof LocalPlayer player)) {
            return;
        }
        TransformerData data = ClientState.get(player.getId());
        if (!data.character().isTransformer()) {
            return;
        }
        float scale = Math.max(1.0F, event.getEntityScalingFactor());
        if (!data.isVehicle()) {
            if (data.character() == TransformerCharacter.OPTIMUS) {
                event.setDistance(18.0F / scale);
            }
            return;
        }
        float distance = data.character() == TransformerCharacter.STARSCREAM ? 9.0F
                : data.character() == TransformerCharacter.OPTIMUS ? 9.0F
                : data.character() == TransformerCharacter.SOUNDWAVE ? 2.5F : 7.0F;
        if (data.hasTrailer()) {
            distance = 10.0F;
        }
        event.setDistance(distance / scale);
    }

    @SubscribeEvent
    public static void onRenderPlayer(RenderPlayerEvent.Pre event) {
        if (!(event.getEntity() instanceof AbstractClientPlayer player)) {
            return;
        }
        TransformerData data = ClientState.get(player.getId());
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
        animatable.syncState(data.character().ordinal(), data.isVehicle(), data.weaponMode(), data.combatMode());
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
        applyHeadRotation(baked, animatable, player, partialTick);

        BakedGeoModel altBaked = RENDERER.getGeoModel().getBakedModel(PlayerTransformerModel.ALT_GEO);
        RENDERER.getGeoModel().handleAnimations(animatable, 0L, state, partialTick);
        applyAltBoneState(altBaked, animatable, data);

        float bodyRot = Mth.rotLerp(partialTick, player.yBodyRotO, player.yBodyRot);
        boolean optimus = data.character() == TransformerCharacter.OPTIMUS;
        boolean soundwaveVehicle = data.character() == TransformerCharacter.SOUNDWAVE && data.isVehicle();
        float scale = animatable.inDedicatedVehiclePhase() || soundwaveVehicle ? 1.0F
                : BASE_SCALE * data.character().scaleMultiplier();

        if (animatable.inDedicatedVehiclePhase()) {
            TransformerCharacter character = data.character();
            boolean ratchet = character == TransformerCharacter.RATCHET;
            BakedGeoModel vehicleModel = RENDERER.getGeoModel().getBakedModel(
                    ratchet ? PlayerTransformerModel.VAN_GEO : PlayerTransformerModel.JET_GEO);
            RENDERER.getGeoModel().handleAnimations(animatable, 0L, state, partialTick);
            float vehicleScaleX = ratchet ? 2.0F : 1.0F;
            float vehicleScaleY = ratchet ? 1.524F : 1.0F;
            float vehicleScaleZ = ratchet ? 1.231F : 1.0F;
            if (!ratchet) {
                vehicleModel.getBone("landing_gear").ifPresent(bone ->
                        bone.setHidden(!player.onGround()));
                float pitch = player.onGround() ? 0.0F
                        : Mth.lerp(partialTick, player.xRotO, player.getXRot());
                vehicleModel.getBone("fuselage").ifPresent(bone ->
                        bone.setRotX(-pitch * Mth.DEG_TO_RAD));
            }
            poseStack.pushPose();
            poseStack.mulPose(Axis.YP.rotationDegrees(180.0F - bodyRot));
            poseStack.scale(vehicleScaleX, vehicleScaleY, vehicleScaleZ);
            RENDERER.reRender(vehicleModel, poseStack, bufferSource, animatable,
                    RenderType.entityTranslucent(ratchet ? PlayerTransformerModel.VAN_TEXTURE
                            : PlayerTransformerModel.JET_TEXTURE), null,
                    partialTick, packedLight, OverlayTexture.NO_OVERLAY, 0xFFFFFFFF);
            poseStack.popPose();
            return;
        }

        poseStack.pushPose();
        poseStack.mulPose(Axis.YP.rotationDegrees(180.0F - bodyRot));
        poseStack.scale(scale, scale, scale);
        RENDERER.render(baked, poseStack, bufferSource, animatable, partialTick, packedLight);
        RENDERER.reRender(altBaked, poseStack, bufferSource, animatable,
                RenderType.entityTranslucent(PlayerTransformerModel.ALT_TEXTURE), null,
                partialTick, packedLight, OverlayTexture.NO_OVERLAY, 0xFFFFFFFF);
        poseStack.popPose();
        if (optimus && data.isVehicle() && data.hasTrailer()) {
            renderTrailer(poseStack, bufferSource, animatable, partialTick, packedLight, bodyRot);
        }
    }

    private static void applyHeadRotation(BakedGeoModel baked, PlayerTransformerAnimatable animatable,
                                          AbstractClientPlayer player, float partialTick) {
        if (animatable.isVehicle()) {
            return;
        }
        float headPitch = Mth.lerp(partialTick, player.xRotO, player.getXRot());
        float headYaw = Mth.wrapDegrees(Mth.rotLerp(partialTick, player.yHeadRotO, player.yHeadRot)
                - Mth.rotLerp(partialTick, player.yBodyRotO, player.yBodyRot));
        baked.getBone("head").ifPresent(head -> {
            head.setRotX(-headPitch * Mth.DEG_TO_RAD);
            head.setRotY(headYaw * Mth.DEG_TO_RAD);
        });
    }

    private static void applyAltBoneState(BakedGeoModel altBaked, PlayerTransformerAnimatable animatable,
                                          TransformerData data) {
        TransformerCharacter character = data.character();
        boolean vehicle = data.isVehicle();
        boolean isStarscream = character == TransformerCharacter.STARSCREAM;
        boolean isOptimus = character == TransformerCharacter.OPTIMUS;
        boolean ratchetGround = vehicle && character == TransformerCharacter.RATCHET;

        altBaked.getBone("alt_bumper").ifPresent(bone -> bone.setHidden(!ratchetGround));
        altBaked.getBone("alt_pipes").ifPresent(bone -> bone.setHidden(true));
        altBaked.getBone("alt_siren").ifPresent(bone ->
                bone.setHidden(!vehicle || character != TransformerCharacter.RATCHET));
        altBaked.getBone("seeker_nose").ifPresent(bone ->
                bone.setHidden(!vehicle || !isStarscream));
        altBaked.getBone("seeker_wings").ifPresent(bone -> bone.setHidden(!isStarscream));
        altBaked.getBone("seeker_robot_wings").ifPresent(bone ->
                bone.setHidden(!isStarscream || vehicle));
        altBaked.getBone("null_ray_right").ifPresent(bone ->
                bone.setHidden(!isStarscream || vehicle));
        altBaked.getBone("null_ray_left").ifPresent(bone ->
                bone.setHidden(!isStarscream || vehicle));
        altBaked.getBone("shoulder_cannon").ifPresent(bone ->
                bone.setHidden(!(character == TransformerCharacter.SOUNDWAVE && !vehicle)));
        altBaked.getBone("optimus_helmet_ears").ifPresent(bone ->
                bone.setHidden(!isOptimus || vehicle));
        altBaked.getBone("pipe_right").ifPresent(bone -> bone.setHidden(!isOptimus));
        altBaked.getBone("pipe_left").ifPresent(bone -> bone.setHidden(!isOptimus));
        for (String legWheel : new String[]{"wheel_rl1", "wheel_rl2", "wheel_rr1", "wheel_rr2"}) {
            altBaked.getBone(legWheel).ifPresent(bone -> bone.setHidden(!isOptimus));
        }
        for (String frontWheel : new String[]{"wheel_fl", "wheel_fr"}) {
            altBaked.getBone(frontWheel).ifPresent(bone ->
                    bone.setHidden(!isOptimus || !vehicle));
        }
        for (String wheel : new String[]{"front_wheels", "rear_wheels", "rear_wheels_lower"}) {
            altBaked.getBone(wheel).ifPresent(bone -> bone.setHidden(!ratchetGround));
        }
        for (String weapon : new String[]{"energon_axe", "ratchet_scalpel", "null_blade",
                "optimus_blaster", "ratchet_tool"}) {
            altBaked.getBone(weapon).ifPresent(bone -> bone.setHidden(true));
        }
        if (data.weaponTimer() > 0 && !vehicle) {
            if (data.weaponMode() == 1) {
                String melee = character == TransformerCharacter.OPTIMUS ? "energon_axe"
                        : character == TransformerCharacter.RATCHET ? "ratchet_scalpel" : "null_blade";
                altBaked.getBone(melee).ifPresent(bone -> bone.setHidden(false));
            } else if (data.weaponMode() == 2 && !isStarscream) {
                String ranged = rangedBoneFor(character);
                altBaked.getBone(ranged).ifPresent(bone -> bone.setHidden(false));
            }
        }
    }

    private static void renderTrailer(PoseStack poseStack, MultiBufferSource bufferSource,
                                      PlayerTransformerAnimatable animatable, float partialTick, int packedLight,
                                      float bodyRot) {
        BakedGeoModel trailer = RENDERER.getGeoModel().getBakedModel(PlayerTransformerModel.TRAILER_GEO);
        for (String wheel : new String[]{"trailer_wheel_fl", "trailer_wheel_fr",
                "trailer_wheel_rl", "trailer_wheel_rr"}) {
            trailer.getBone(wheel).ifPresent(bone ->
                    bone.setRotX((float) animatable.wheelAngle()));
        }
        poseStack.pushPose();
        poseStack.mulPose(Axis.YP.rotationDegrees(180.0F - bodyRot));
        poseStack.translate(0.0D, 0.0D, 2.5D);
        RENDERER.reRender(trailer, poseStack, bufferSource, animatable,
                RenderType.entityTranslucent(PlayerTransformerModel.TRAILER_TEXTURE), null,
                partialTick, packedLight, OverlayTexture.NO_OVERLAY, 0xFFFFFFFF);
        poseStack.popPose();
    }

    @SubscribeEvent
    public static void onRenderHand(RenderHandEvent event) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer player = mc.player;
        if (player == null) {
            return;
        }
        TransformerData data = ClientState.get(player.getId());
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
        renderFirstPersonArm(event, player, data);
    }

    private static String rangedBoneFor(TransformerCharacter character) {
        return switch (character) {
            case OPTIMUS -> "optimus_blaster";
            case RATCHET -> "ratchet_tool";
            case SOUNDWAVE -> "soundwave_blaster";
            default -> "null_ray_right";
        };
    }

    private static void renderFirstPersonArm(RenderHandEvent event, LocalPlayer player, TransformerData data) {
        TransformerCharacter character = data.character();
        HumanoidArm arm = event.getHand() == InteractionHand.MAIN_HAND
                ? player.getMainArm()
                : player.getMainArm().getOpposite();
        boolean right = arm != HumanoidArm.LEFT;
        float side = right ? 1.0F : -1.0F;
        float swing = event.getSwingProgress();
        float equip = event.getEquipProgress();
        float partialTick = event.getPartialTick();

        PlayerTransformerAnimatable animatable = PlayerTransformerAnimatable.get(player.getUUID());
        animatable.syncState(data.character().ordinal(), data.isVehicle(), data.weaponMode(), data.combatMode());

        BakedGeoModel baked = RENDERER.getGeoModel().getBakedModel(PlayerTransformerModel.GEO);
        AnimationState<PlayerTransformerAnimatable> state =
                new AnimationState<>(animatable, 0.0F, 0.0F, partialTick, false);
        RENDERER.getGeoModel().handleAnimations(animatable, 0L, state, partialTick);
        for (String boneName : new String[]{"root", "body", "right_arm", "left_arm"}) {
            baked.getBone(boneName).ifPresent(ClientEvents::neutralizeBone);
        }
        String armBone = right ? "right_arm" : "left_arm";

        BakedGeoModel altBaked = RENDERER.getGeoModel().getBakedModel(PlayerTransformerModel.ALT_GEO);
        RENDERER.getGeoModel().handleAnimations(animatable, 0L, state, partialTick);
        for (String boneName : new String[]{"root", "body", "right_arm", "left_arm"}) {
            altBaked.getBone(boneName).ifPresent(ClientEvents::neutralizeBone);
        }
        String weaponBone = null;
        boolean starscream = character == TransformerCharacter.STARSCREAM;
        if (starscream) {
            weaponBone = right ? "null_ray_right" : "null_ray_left";
        } else if (data.weaponTimer() > 0 && data.weaponMode() == 1) {
            weaponBone = character == TransformerCharacter.OPTIMUS ? "energon_axe"
                    : character == TransformerCharacter.RATCHET ? "ratchet_scalpel" : "null_blade";
        } else if (data.weaponTimer() > 0 && data.weaponMode() == 2) {
            weaponBone = right ? rangedBoneFor(character) : null;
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
        pose.scale(0.9F, 0.9F, 0.9F);
        pose.translate(0.0F, 1.4F, 0.0F);

        VertexConsumer armVertex = buffer.getBuffer(
                RenderType.entityTranslucent(PlayerTransformerModel.textureFor(character)));
        renderArmCubes(pose, baked, armBone, armVertex, light);
        if (weaponBone != null) {
            VertexConsumer weaponVertex = buffer.getBuffer(
                    RenderType.entityTranslucent(PlayerTransformerModel.ALT_TEXTURE));
            renderArmCubes(pose, altBaked, armBone, weaponVertex, light);
            renderWeaponCubes(pose, altBaked, armBone, weaponBone, weaponVertex, light);
        }
        pose.popPose();
    }

    private static void neutralizeBone(GeoBone bone) {
        bone.setRotX(0.0F);
        bone.setRotY(0.0F);
        bone.setRotZ(0.0F);
        bone.updatePosition(0.0F, 0.0F, 0.0F);
    }

    private static void renderArmCubes(PoseStack pose, BakedGeoModel model, String armBone,
                                       VertexConsumer vertex, int light) {
        GeoBone root = model.getBone("root").orElse(null);
        GeoBone body = model.getBone("body").orElse(null);
        GeoBone arm = model.getBone(armBone).orElse(null);
        if (arm == null) {
            return;
        }
        pose.pushPose();
        if (root != null) {
            RenderUtil.prepMatrixForBone(pose, root);
        }
        if (body != null) {
            RenderUtil.prepMatrixForBone(pose, body);
        }
        RenderUtil.prepMatrixForBone(pose, arm);
        RENDERER.renderCubesOfBone(pose, arm, vertex, light, OverlayTexture.NO_OVERLAY, 0xFFFFFFFF);
        pose.popPose();
    }

    private static void renderWeaponCubes(PoseStack pose, BakedGeoModel model, String armBone,
                                          String weaponBone, VertexConsumer vertex, int light) {
        GeoBone root = model.getBone("root").orElse(null);
        GeoBone body = model.getBone("body").orElse(null);
        GeoBone arm = model.getBone(armBone).orElse(null);
        GeoBone weapon = model.getBone(weaponBone).orElse(null);
        if (weapon == null) {
            return;
        }
        pose.pushPose();
        if (root != null) {
            RenderUtil.prepMatrixForBone(pose, root);
        }
        if (body != null) {
            RenderUtil.prepMatrixForBone(pose, body);
        }
        if (arm != null) {
            RenderUtil.prepMatrixForBone(pose, arm);
        }
        RenderUtil.prepMatrixForBone(pose, weapon);
        RENDERER.renderCubesOfBone(pose, weapon, vertex, light, OverlayTexture.NO_OVERLAY, 0xFFFFFFFF);
        pose.popPose();
    }

    private ClientEvents() {
    }
}
