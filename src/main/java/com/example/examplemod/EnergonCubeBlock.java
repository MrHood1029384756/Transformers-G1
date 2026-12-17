package com.example.examplemod;

import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.storage.loot.LootParams;
import net.minecraft.world.level.storage.loot.parameters.LootContextParams;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;
import net.neoforged.neoforge.fluids.FluidStack;
import net.neoforged.neoforge.fluids.capability.IFluidHandler;

import java.util.Iterator;
import java.util.List;

public class EnergonCubeBlock extends Block implements EntityBlock {
    public static final IntegerProperty CHARGE = IntegerProperty.create("charge", 0, 5);
    public static final VoxelShape SHAPE = Block.box(1.0D, 0.0D, 1.0D, 15.0D, 16.0D, 15.0D);

    public EnergonCubeBlock() {
        super(Properties.of()
                .mapColor(net.minecraft.world.level.material.MapColor.COLOR_PURPLE)
                .strength(1.2F)
                .sound(net.minecraft.world.level.block.SoundType.AMETHYST)
                .lightLevel(state -> switch (state.getValue(CHARGE)) {
                    case 0 -> 0;
                    case 5 -> 15;
                    default -> 2 + (state.getValue(CHARGE) - 1) * 4;
                })
                .noOcclusion());
        registerDefaultState(this.stateDefinition.any().setValue(CHARGE, 0));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(CHARGE);
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPE;
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new EnergonCubeBlockEntity(pos, state);
    }

    @Override
    public <T extends BlockEntity> BlockEntityTicker<T> getTicker(Level level, BlockState state,
                                                                  BlockEntityType<T> type) {
        if (level.isClientSide || type != TransformerRegistry.ENERGON_CUBE_ENTITY.get()) {
            return null;
        }
        return (BlockEntityTicker<T>) (BlockEntityTicker<EnergonCubeBlockEntity>) EnergonCubeBlockEntity::serverTick;
    }

    @Override
    public void setPlacedBy(Level level, BlockPos pos, BlockState state,
                            net.minecraft.world.entity.LivingEntity placer, ItemStack stack) {
        super.setPlacedBy(level, pos, state, placer, stack);
        if (level.getBlockEntity(pos) instanceof EnergonCubeBlockEntity cube) {
            CompoundTag tag = stack.getOrDefault(DataComponents.CUSTOM_DATA,
                    net.minecraft.world.item.component.CustomData.EMPTY).copyTag();
            if (tag.contains("Sips")) {
                cube.setSips(tag.getInt("Sips"), level, pos);
            }
        }
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos,
                                               Player player, BlockHitResult hit) {
        if (!(level.getBlockEntity(pos) instanceof EnergonCubeBlockEntity cube)) {
            return InteractionResult.PASS;
        }
        if (cube.getSips() > 0) {
            if (!level.isClientSide) {
                cube.drink(player, level, pos);
            }
            return InteractionResult.sidedSuccess(level.isClientSide);
        }
        return InteractionResult.PASS;
    }

    @Override
    protected net.minecraft.world.ItemInteractionResult useItemOn(ItemStack stack, BlockState state, Level level,
                                                                  BlockPos pos, Player player, InteractionHand hand,
                                                                  BlockHitResult hit) {
        if (!(level.getBlockEntity(pos) instanceof EnergonCubeBlockEntity cube)) {
            return net.minecraft.world.ItemInteractionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
        }
        if (cube.getSips() > 0) {
            return net.minecraft.world.ItemInteractionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
        }
        if (stack.is(TransformerRegistry.GEM_TAG) && !cube.isProcessing()) {
            int count = player.isShiftKeyDown() ? stack.getCount() : 1;
            int accepted = cube.acceptCrystals(count, level.isClientSide);
            if (accepted > 0) {
                if (!level.isClientSide) {
                    stack.shrink(accepted);
                    level.playSound(null, pos, SoundEvents.AMETHYST_BLOCK_CHIME,
                            SoundSource.BLOCKS, 0.9F, 1.2F);
                }
                return net.minecraft.world.ItemInteractionResult.sidedSuccess(level.isClientSide);
            }
            return net.minecraft.world.ItemInteractionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
        }
        if (stack.getItem() instanceof net.minecraft.world.item.BucketItem bucket) {
            net.minecraft.world.level.material.Fluid content = bucket.content;
            if (isFuelFluid(content) && !cube.isCharged()) {
                if (!level.isClientSide) {
                    cube.acceptFluid(new FluidStack(content, 1000), false);
                    level.playSound(null, pos, SoundEvents.BUCKET_EMPTY,
                            SoundSource.BLOCKS, 0.9F, 1.0F);
                    if (!player.getAbilities().instabuild) {
                        player.setItemInHand(hand, new ItemStack(net.minecraft.world.item.Items.BUCKET));
                    }
                }
                return net.minecraft.world.ItemInteractionResult.sidedSuccess(level.isClientSide);
            }
            return net.minecraft.world.ItemInteractionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
        }
        return net.minecraft.world.ItemInteractionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
    }

    public static boolean isFuel(FluidStack stack) {
        return isFuelFluid(stack.getFluid());
    }

    public static boolean isFuelFluid(net.minecraft.world.level.material.Fluid fluid) {
        return fluid.is(net.minecraft.tags.FluidTags.LAVA)
                || fluid.is(TransformersG1Mod.FUEL_FLUID_TAG);
    }

    public static boolean isGem(ItemStack stack) {
        return stack.is(TransformerRegistry.GEM_TAG);
    }

    @Override
    protected List<ItemStack> getDrops(BlockState state, LootParams.Builder builder) {
        List<ItemStack> drops = super.getDrops(state, builder);
        BlockEntity be = builder.getOptionalParameter(LootContextParams.BLOCK_ENTITY);
        if (be instanceof EnergonCubeBlockEntity cube && cube.getSips() > 0) {
            Iterator<ItemStack> it = drops.iterator();
            List<ItemStack> extra = new java.util.ArrayList<>();
            while (it.hasNext()) {
                ItemStack drop = it.next();
                if (drop.is(TransformerRegistry.ENERGON_CUBE_ITEM.get())) {
                    it.remove();
                    extra.add(EnergonCubeBlockItem.withSips(drop, cube.getSips()));
                }
            }
            drops.addAll(extra);
        }
        return drops;
    }

    @Override
    public ItemStack getCloneItemStack(LevelReader level, BlockPos pos, BlockState state) {
        ItemStack stack = super.getCloneItemStack(level, pos, state);
        if (level.getBlockEntity(pos) instanceof EnergonCubeBlockEntity cube && cube.getSips() > 0) {
            return EnergonCubeBlockItem.withSips(stack, cube.getSips());
        }
        return stack;
    }
}
