import { GameProvider, useGame, GAME_SCREENS } from './context/GameContext';
import StartScreen from './components/StartScreen';
import DraftScreen from './components/DraftScreen';
import ResultScreen from './components/ResultScreen';

function AppContent() {
  const { currentScreen } = useGame();

  return (
    <>
      {currentScreen === GAME_SCREENS.START && <StartScreen />}
      {currentScreen === GAME_SCREENS.DRAFT && <DraftScreen />}
      {currentScreen === GAME_SCREENS.RESULT && <ResultScreen />}
    </>
  );
}

function App() {
  return (
    <GameProvider>
      <AppContent />
    </GameProvider>
  );
}

export default App;
