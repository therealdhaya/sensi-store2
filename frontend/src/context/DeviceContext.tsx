import React, { createContext, useContext, useState } from 'react';
import { Device } from '../types';

interface DeviceContextType {
  selectedOS: 'all' | 'android' | 'ios';
  setSelectedOS: (os: 'all' | 'android' | 'ios') => void;
  selectedBrand: string;
  setSelectedBrand: (b: string) => void;
  selectedModel: string;
  setSelectedModel: (m: string) => void;
  activeDevice: Device | null;
  setActiveDevice: (d: Device | null) => void;
  resetFilter: () => void;
}

const DeviceContext = createContext<DeviceContextType | undefined>(undefined);

export const DeviceProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [selectedOS, setSelectedOS] = useState<'all' | 'android' | 'ios'>('all');
  const [selectedBrand, setSelectedBrand] = useState<string>('All');
  const [selectedModel, setSelectedModel] = useState<string>('All');
  const [activeDevice, setActiveDevice] = useState<Device | null>(null);

  const resetFilter = () => {
    setSelectedOS('all');
    setSelectedBrand('All');
    setSelectedModel('All');
    setActiveDevice(null);
  };

  return (
    <DeviceContext.Provider value={{
      selectedOS,
      setSelectedOS,
      selectedBrand,
      setSelectedBrand,
      selectedModel,
      setSelectedModel,
      activeDevice,
      setActiveDevice,
      resetFilter
    }}>
      {children}
    </DeviceContext.Provider>
  );
};

export const useDevice = () => {
  const context = useContext(DeviceContext);
  if (!context) throw new Error('useDevice must be used within a DeviceProvider');
  return context;
};
