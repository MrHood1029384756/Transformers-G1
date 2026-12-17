package com.example.examplemod.client;

import com.example.examplemod.LaserBoltEntity;
import com.example.examplemod.TransformersG1Mod;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.phys.Vec3;
import software.bernie.geckolib.model.GeoModel;
import software.bernie.geckolib.renderer.GeoEntityRenderer;

public class LaserBoltRenderer extends GeoEntityRenderer<LaserBoltEntity> {
    public LaserBoltRenderer(EntityRendererProvider.Context context) {
        super(context, new LaserBoltGeoModel());
    }

    @Override
    public void render(LaserBoltEntity entity, float yaw, float partialTick, PoseStack poseStack,
                       MultiBufferSource bufferSource, int packedLight) {
        if (entity.isHeavy()) {
            poseStack.pushPose();
            poseStack.scale(1.8F, 1.8F, 1.8F);
            super.render(entity, yaw, partialTick, poseStack, bufferSource, packedLight);
            poseStack.popPose();
            return;
        }
        super.render(entity, yaw, partialTick, poseStack, bufferSource, packedLight);
    }

    @Override
    protected void applyRotations(LaserBoltEntity entity, PoseStack poseStack,
                                  float rotationYaw, float partialTick, float rotationPitch, float ageInTicks) {
        Vec3 motion = entity.getDeltaMovement();
        float yaw;
        float pitch;
        if (motion.lengthSqr() > 1.0E-6D) {
            yaw = (float) (Math.atan2(motion.x, motion.z) * (180.0D / Math.PI));
            pitch = (float) (Math.atan2(motion.y, motion.horizontalDistance()) * (180.0D / Math.PI));
        } else {
            yaw = entity.getYRot();
            pitch = entity.getXRot();
        }
        poseStack.mulPose(Axis.YP.rotationDegrees(180.0F + yaw));
        poseStack.mulPose(Axis.XP.rotationDegrees(pitch));
    }

    public static class LaserBoltGeoModel extends GeoModel<LaserBoltEntity> {
        @Override
        public ResourceLocation getModelResource(LaserBoltEntity animatable) {
            return animatable.isBlue() ? rl("geo/laser_blue.geo.json") : rl("geo/laser_red.geo.json");
        }

        @Override
        public ResourceLocation getTextureResource(LaserBoltEntity animatable) {
            return animatable.isBlue() ? rl("textures/entity/laser_blue.png")
                    : rl("textures/entity/laser_red.png");
        }

        @Override
        public ResourceLocation getAnimationResource(LaserBoltEntity animatable) {
            return rl("animations/ion_blaster.animation.json");
        }
    }

    private static ResourceLocation rl(String path) {
        return ResourceLocation.fromNamespaceAndPath(TransformersG1Mod.MODID, path);
    }
}
