package com.example.examplemod;

import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import software.bernie.geckolib.animatable.GeoItem;
import software.bernie.geckolib.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.animation.AnimatableManager;
import software.bernie.geckolib.animation.AnimationController;
import software.bernie.geckolib.animation.RawAnimation;
import software.bernie.geckolib.util.GeckoLibUtil;

public class MatrixOfLeadershipItem extends Item implements GeoItem {
    public static final float ENERGON_BOOST = 5.0F;
    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);

    public MatrixOfLeadershipItem(Properties properties) {
        super(properties);
    }

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        controllers.add(new AnimationController<>(this, "matrix_controller", 4,
                state -> state.setAndContinue(RawAnimation.begin().thenLoop("idle"))));
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return this.cache;
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (!level.isClientSide) {
            if (player.getCooldowns().isOnCooldown(this)) {
                return InteractionResultHolder.fail(stack);
            }
            player.getCooldowns().addCooldown(this, 40);
            ModAttachmentsAndNetwork.TransformerState state =
                    player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
            if (state.ratchetEquipped()) {
                TransformerActionHandler.addEnergon(player, ENERGON_BOOST);
                player.displayClientMessage(
                        Component.translatable("message.transformers_g1.matrix_energon"), true);
            } else {
                player.displayClientMessage(
                        Component.translatable("message.transformers_g1.matrix_opened"), true);
            }
            player.level().playSound(null, player.blockPosition(),
                    TransformerRegistry.ENERGON_PICKUP_SOUND.get(), SoundSource.PLAYERS, 1.0F, 1.2F);
        } else {
            this.triggerAnim(player, GeoItem.getId(stack), "matrix_controller", "open");
        }
        player.swing(hand, true);
        return InteractionResultHolder.sidedSuccess(stack, level.isClientSide());
    }
}
