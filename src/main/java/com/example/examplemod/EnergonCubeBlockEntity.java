package com.example.examplemod;

import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundBlockEntityDataPacket;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.energy.IEnergyStorage;
import net.neoforged.neoforge.fluids.FluidStack;
import net.neoforged.neoforge.fluids.capability.IFluidHandler;
import net.neoforged.neoforge.items.IItemHandler;

public class EnergonCubeBlockEntity extends BlockEntity
        implements software.bernie.geckolib.animatable.GeoBlockEntity {
    private final software.bernie.geckolib.animatable.instance.AnimatableInstanceCache cache =
            software.bernie.geckolib.util.GeckoLibUtil.createInstanceCache(this);

    public static final int MAX_SIPS = 5;
    public static final int MAX_ENERGY = 5000;
    public static final int MAX_FLUID = 5000;
    public static final int MAX_CRYSTALS = 32;
    public static final int CYCLE_TICKS = 1200;

    private int sips;
    private int energy;
    private int fluid;
    private int crystals;
    private float workRemaining;
    private float workTotal;

    public EnergonCubeBlockEntity(BlockPos pos, BlockState state) {
        super(TransformerRegistry.ENERGON_CUBE_ENTITY.get(), pos, state);
    }

    public int getSips() {
        return this.sips;
    }

    public int getEnergy() {
        return this.energy;
    }

    public int getFluid() {
        return this.fluid;
    }

    public int getCrystals() {
        return this.crystals;
    }

    public boolean isCharged() {
        return this.sips > 0;
    }

    public boolean isProcessing() {
        return this.workRemaining > 0.0F;
    }

    public float progress() {
        return this.workTotal <= 0.0F ? 0.0F : 1.0F - this.workRemaining / this.workTotal;
    }

    public int chargeLevel() {
        if (this.sips > 0) {
            return 5;
        }
        if (this.workRemaining > 0.0F) {
            return Math.clamp(1 + (int) (progress() * 3.0F), 1, 4);
        }
        return 0;
    }

    public void setSips(int value, Level level, BlockPos pos) {
        this.sips = Math.clamp(value, 0, MAX_SIPS);
        updateState(level, pos);
    }

    private void updateState(Level level, BlockPos pos) {
        BlockState state = level.getBlockState(pos);
        int target = chargeLevel();
        if (state.getBlock() instanceof EnergonCubeBlock
                && state.getValue(EnergonCubeBlock.CHARGE) != target) {
            level.setBlock(pos, state.setValue(EnergonCubeBlock.CHARGE, target), 3);
        }
        setChanged();
        level.sendBlockUpdated(pos, getBlockState(), getBlockState(), 3);
    }

    public boolean acceptEnergy(int amount, boolean simulate) {
        if (this.sips > 0 || this.energy >= MAX_ENERGY) {
            return false;
        }
        int accepted = Math.min(amount, MAX_ENERGY - this.energy);
        if (accepted <= 0) {
            return false;
        }
        if (!simulate) {
            this.energy += accepted;
            addWork(accepted * (CYCLE_TICKS / 1000.0F));
            updateState(level, worldPosition);
        }
        return accepted > 0;
    }

    public boolean acceptFluid(FluidStack stack, boolean simulate) {
        if (this.sips > 0 || this.fluid >= MAX_FLUID || stack.isEmpty()) {
            return false;
        }
        if (!EnergonCubeBlock.isFuel(stack)) {
            return false;
        }
        int accepted = Math.min(stack.getAmount(), MAX_FLUID - this.fluid);
        if (accepted <= 0) {
            return false;
        }
        if (!simulate) {
            this.fluid += accepted;
            addWork(accepted * (CYCLE_TICKS / 1000.0F));
            updateState(level, worldPosition);
        }
        return true;
    }

    public int acceptCrystals(int count, boolean simulate) {
        if (this.sips > 0) {
            return 0;
        }
        int accepted = Math.min(count, MAX_CRYSTALS - this.crystals);
        if (accepted <= 0) {
            return 0;
        }
        if (!simulate) {
            this.crystals += accepted;
            addWork(accepted * (CYCLE_TICKS / (float) MAX_CRYSTALS));
            updateState(level, worldPosition);
        }
        return accepted;
    }

    private void addWork(float ticks) {
        if (this.workRemaining <= 0.0F) {
            this.workTotal = ticks;
            this.workRemaining = ticks;
        } else {
            this.workTotal += ticks;
            this.workRemaining += ticks;
        }
    }

    public static void serverTick(Level level, BlockPos pos, BlockState state, EnergonCubeBlockEntity cube) {
        if (cube.workRemaining <= 0.0F) {
            return;
        }
        float before = cube.progress();
        cube.workRemaining = Math.max(0.0F, cube.workRemaining - 1.0F);
        if (cube.workRemaining <= 0.0F) {
            cube.energy = 0;
            cube.fluid = 0;
            cube.crystals = 0;
            cube.workTotal = 0.0F;
            cube.sips = MAX_SIPS;
            level.playSound(null, pos, SoundEvents.BEACON_ACTIVATE, SoundSource.BLOCKS, 0.8F, 1.4F);
            cube.updateState(level, pos);
            return;
        }
        float after = cube.progress();
        int expected = 1 + (int) (before * 3.0F);
        if (1 + (int) (after * 3.0F) != expected) {
            cube.updateState(level, pos);
        } else if (cube.workRemaining % 20.0F < 1.0F) {
            cube.setChanged();
        }
        if (level.random.nextInt(6) == 0) {
            Vec3 center = Vec3.atCenterOf(pos).add(0.0D, -0.25D, 0.0D);
            level.addParticle(new DustParticleOptions(
                            new org.joml.Vector3f(0.92F, 0.36F, 0.84F), 1.0F),
                    center.x + (level.random.nextDouble() - 0.5D) * 0.8D,
                    center.y + (level.random.nextDouble() - 0.2D) * after * 0.7D,
                    center.z + (level.random.nextDouble() - 0.5D) * 0.8D,
                    0.0D, 0.04D, 0.0D);
            if (level.random.nextInt(3) == 0) {
                level.addParticle(ParticleTypes.END_ROD, center.x, center.y + 0.2D, center.z,
                        0.0D, 0.05D, 0.0D);
            }
        }
    }

    public void drink(Player player, Level level, BlockPos pos) {
        if (this.sips <= 0) {
            return;
        }
        float energon = player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE).energon();
        if (energon >= TransformerActionHandler.ENERGON_MAX - 0.01F) {
            player.displayClientMessage(Component.translatable("message.transformers_g1.energon_full"), true);
            return;
        }
        if (!player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE).ratchetEquipped()) {
            player.displayClientMessage(
                    Component.translatable("message.transformers_g1.energon_humans_only"), true);
            return;
        }
        float restored = Math.min(5.0F, TransformerActionHandler.ENERGON_MAX - energon);
        TransformerActionHandler.addEnergon(player, restored);
        this.sips--;
        level.playSound(null, pos, SoundEvents.GENERIC_DRINK, SoundSource.BLOCKS, 0.8F, 1.1F);
        if (this.sips == 0) {
            level.playSound(null, pos, SoundEvents.GLASS_PLACE, SoundSource.BLOCKS, 0.6F, 0.8F);
        }
        player.displayClientMessage(
                Component.translatable("message.transformers_g1.energon_restored", restored), true);
        updateState(level, pos);
    }

    public IEnergyStorage energyStorage() {
        return new IEnergyStorage() {
            @Override
            public int receiveEnergy(int amount, boolean simulate) {
                return acceptEnergy(amount, simulate) ? Math.min(amount, MAX_ENERGY - energy) : 0;
            }

            @Override
            public int extractEnergy(int amount, boolean simulate) {
                return 0;
            }

            @Override
            public int getEnergyStored() {
                return energy;
            }

            @Override
            public int getMaxEnergyStored() {
                return MAX_ENERGY;
            }

            @Override
            public boolean canExtract() {
                return false;
            }

            @Override
            public boolean canReceive() {
                return sips <= 0 && energy < MAX_ENERGY;
            }
        };
    }

    public IFluidHandler fluidHandler() {
        return new IFluidHandler() {
            @Override
            public int getTanks() {
                return 1;
            }

            @Override
            public FluidStack getFluidInTank(int tank) {
                return new FluidStack(net.minecraft.world.level.material.Fluids.LAVA, fluid);
            }

            @Override
            public int getTankCapacity(int tank) {
                return MAX_FLUID;
            }

            @Override
            public boolean isFluidValid(int tank, FluidStack stack) {
                return EnergonCubeBlock.isFuel(stack);
            }

            @Override
            public int fill(FluidStack resource, IFluidHandler.FluidAction action) {
                if (resource.isEmpty() || !isFluidValid(0, resource)) {
                    return 0;
                }
                int accepted = Math.min(resource.getAmount(), MAX_FLUID - fluid);
                if (accepted > 0 && action.execute()) {
                    acceptFluid(new FluidStack(resource.getFluid(), accepted), false);
                }
                return accepted;
            }

            @Override
            public FluidStack drain(FluidStack resource, IFluidHandler.FluidAction action) {
                return FluidStack.EMPTY;
            }

            @Override
            public FluidStack drain(int maxDrain, IFluidHandler.FluidAction action) {
                return FluidStack.EMPTY;
            }
        };
    }

    public IItemHandler itemHandler() {
        return new IItemHandler() {
            @Override
            public int getSlots() {
                return 1;
            }

            @Override
            public ItemStack getStackInSlot(int slot) {
                return ItemStack.EMPTY;
            }

            @Override
            public ItemStack insertItem(int slot, ItemStack stack, boolean simulate) {
                if (stack.isEmpty() || !EnergonCubeBlock.isGem(stack)) {
                    return stack;
                }
                int accepted = acceptCrystals(stack.getCount(), true);
                if (accepted <= 0) {
                    return stack;
                }
                if (!simulate) {
                    acceptCrystals(accepted, false);
                }
                return accepted == stack.getCount() ? ItemStack.EMPTY
                        : stack.copyWithCount(stack.getCount() - accepted);
            }

            @Override
            public ItemStack extractItem(int slot, int amount, boolean simulate) {
                return ItemStack.EMPTY;
            }

            @Override
            public int getSlotLimit(int slot) {
                return MAX_CRYSTALS;
            }

            @Override
            public boolean isItemValid(int slot, ItemStack stack) {
                return EnergonCubeBlock.isGem(stack);
            }
        };
    }

    @Override
    protected void saveAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.saveAdditional(tag, registries);
        tag.putInt("Sips", this.sips);
        tag.putInt("Energy", this.energy);
        tag.putInt("Fluid", this.fluid);
        tag.putInt("Crystals", this.crystals);
        tag.putFloat("WorkRemaining", this.workRemaining);
        tag.putFloat("WorkTotal", this.workTotal);
    }

    @Override
    protected void loadAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.loadAdditional(tag, registries);
        this.sips = Math.clamp(tag.getInt("Sips"), 0, MAX_SIPS);
        this.energy = Math.clamp(tag.getInt("Energy"), 0, MAX_ENERGY);
        this.fluid = Math.clamp(tag.getInt("Fluid"), 0, MAX_FLUID);
        this.crystals = Math.clamp(tag.getInt("Crystals"), 0, MAX_CRYSTALS);
        this.workRemaining = Math.max(0.0F, tag.getFloat("WorkRemaining"));
        this.workTotal = Math.max(0.0F, tag.getFloat("WorkTotal"));
    }

    @Override
    public CompoundTag getUpdateTag(HolderLookup.Provider registries) {
        CompoundTag tag = super.getUpdateTag(registries);
        tag.putInt("Sips", this.sips);
        tag.putFloat("Progress", progress());
        return tag;
    }

    @Override
    public ClientboundBlockEntityDataPacket getUpdatePacket() {
        return ClientboundBlockEntityDataPacket.create(this);
    }

    @Override
    public void registerControllers(software.bernie.geckolib.animation.AnimatableManager.ControllerRegistrar controllers) {
    }

    @Override
    public software.bernie.geckolib.animatable.instance.AnimatableInstanceCache getAnimatableInstanceCache() {
        return this.cache;
    }
}
