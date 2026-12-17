package com.example.examplemod;

import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

public class EnergonCubeItem extends Item {
    public EnergonCubeItem(Properties properties) {
        super(properties.food(new net.minecraft.world.food.FoodProperties.Builder()
                .nutrition(4)
                .saturationModifier(0.6F)
                .alwaysEdible()
                .build()));
    }

    @Override
    public ItemStack finishUsingItem(ItemStack stack, Level level, LivingEntity entity) {
        if (entity instanceof Player player && !level.isClientSide) {
            TransformerActionHandler.addEnergon(player, TransformerActionHandler.ENERGON_RATION_VALUE);
            player.addEffect(new MobEffectInstance(MobEffects.GLOWING, 200, 0));
            level.playSound(null, player.blockPosition(), TransformerRegistry.ENERGON_PICKUP_SOUND.get(),
                    SoundSource.PLAYERS, 0.8F, 1.3F);
        }
        return super.finishUsingItem(stack, level, entity);
    }
}
