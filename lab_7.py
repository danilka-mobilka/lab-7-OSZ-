import math
import random
import array

class ConsoleVisualizer:
    """Клас для створення консольної графіки"""
    
    @staticmethod
    def plot_ascii_chart(data, width=60, height=20, title=""):
        """Створення ASCII графіка в консолі"""
        if len(data) == 0:
            return ""
        
        min_val = min(data)
        max_val = max(data)
        
        if max_val == min_val:
            scaled_data = [height // 2] * len(data)
        else:
            scaled_data = [int((x - min_val) / (max_val - min_val) * (height - 1)) 
                          for x in data]
        
        # Створюємо полотно
        canvas = [[' ' for _ in range(width)] for _ in range(height)]
        
        # Малюємо осі
        for i in range(height):
            canvas[i][0] = '│'
        for j in range(width):
            canvas[height-1][j] = '─'
        canvas[height-1][0] = '└'
        
        # Малюємо дані
        step = max(1, len(data) // width)
        for i in range(min(width, len(data) // step)):
            idx = i * step
            y_pos = height - 1 - scaled_data[idx]
            if 0 <= y_pos < height and 0 <= i < width:
                canvas[y_pos][i] = '●'
        
        # Збираємо результат
        result = f"\n{title}\n"
        for row in canvas:
            result += ''.join(row) + '\n'
        
        return result
    
    @staticmethod
    def print_filter_coefficients(filter_coeffs, name="Фільтр"):
        """Вивід коефіцієнтів фільтра в консоль"""
        print(f"\n{name} (перші 10 коефіцієнтів):")
        for i, coeff in enumerate(filter_coeffs[:10]):
            print(f"  b[{i}] = {coeff:.6f}")
    
    @staticmethod
    def create_ascii_comparison(original_signal, filtered_signals, signals_names, width=50, height=12):
        """Створення ASCII порівняння сигналів"""
        result = "\n📊 Порівняння сигналів:\n"
        
        # Легенда
        result += "Вихідний: ●  "
        symbols = ['▲', '■', '♦', '★', '¤']
        for i, name in enumerate(signals_names):
            result += f"{name}: {symbols[i]}  "
        result += "\n"
        
        # Нормалізуємо сигнали
        all_signals = [original_signal[:width]] + [fs[:width] for fs in filtered_signals]
        normalized_signals = []
        
        for sig in all_signals:
            if len(sig) == 0:
                normalized_signals.append([])
                continue
            min_val = min(sig)
            max_val = max(sig)
            if max_val == min_val:
                normalized_signals.append([height // 2] * len(sig))
            else:
                normalized_signals.append([
                    int((x - min_val) / (max_val - min_val) * (height - 1)) 
                    for x in sig
                ])
        
        # Створюємо полотно
        for h in range(height-1, -1, -1):
            line = ""
            for i in range(min(width, len(original_signal[:width]))):
                chars = []
                # Вихідний сигнал
                if normalized_signals[0][i] == h:
                    chars.append('●')
                
                # Відфільтровані сигнали
                for j in range(1, len(normalized_signals)):
                    if (len(normalized_signals[j]) > i and 
                        normalized_signals[j][i] == h):
                        chars.append(symbols[j-1])
                
                if len(chars) == 0:
                    line += ' '
                elif len(chars) == 1:
                    line += chars[0]
                else:
                    line += '╬'  # Перетин
            result += line + '\n'
        
        result += "─" * width + "\n"
        return result

class MathUtils:
    """Математичні утиліти"""
    
    @staticmethod
    def gaussian(x, mu, sigma):
        """Функція Гаусса"""
        return (1.0 / (sigma * math.sqrt(2 * math.pi))) * math.exp(-0.5 * ((x - mu) / sigma) ** 2)
    
    @staticmethod
    def convolve(signal, kernel):
        """Згортка сигналу з ядром"""
        kernel = list(kernel)
        signal = list(signal)
        n = len(signal)
        k = len(kernel)
        result = [0.0] * n
        
        for i in range(n):
            for j in range(k):
                idx = i + j - k // 2
                if 0 <= idx < n:
                    result[i] += signal[idx] * kernel[j]
        
        return result
    
    @staticmethod
    def standard_deviation(signal):
        """Стандартне відхилення"""
        mean = sum(signal) / len(signal)
        variance = sum((x - mean)**2 for x in signal) / len(signal)
        return math.sqrt(variance)

class GaussianFilter:
    """Клас для реалізації гауссового фільтра"""
    
    def __init__(self, n, mu, sigma):
        self.n = n
        self.mu = mu
        self.sigma = sigma
        self.filter = self.create_gaussian_filter()
    
    def create_gaussian_filter(self):
        """Створення гауссового фільтра"""
        x = [i - self.n//2 for i in range(self.n)]
        gaussian = [MathUtils.gaussian(xi, self.mu, self.sigma) for xi in x]
        # Нормалізація
        total = sum(gaussian)
        return [g / total for g in gaussian]
    
    def apply_filter(self, signal_data):
        return MathUtils.convolve(signal_data, self.filter)
    
    def plot_console(self):
        """Візуалізація фільтра в консолі"""
        print(ConsoleVisualizer.plot_ascii_chart(
            self.filter, 
            title=f"🔷 Гаусів фільтр (n={self.n}, μ={self.mu}, σ={self.sigma})"
        ))
        ConsoleVisualizer.print_filter_coefficients(self.filter, "Гаусів фільтр")

class MovingAverageFilter:
    """Фільтр ковзного середнього"""
    
    def __init__(self, window_size):
        self.window_size = window_size
        self.filter = [1.0 / window_size] * window_size
    
    def apply_filter(self, signal_data):
        return MathUtils.convolve(signal_data, self.filter)
    
    def plot_console(self):
        """Візуалізація фільтра в консолі"""
        print(ConsoleVisualizer.plot_ascii_chart(
            self.filter, 
            title=f"📊 Фільтр ковзного середнього (вікно={self.window_size})"
        ))

class LowPassFilter:
    """Простий RC-фільтр низьких частот"""
    
    def __init__(self, alpha):
        self.alpha = alpha  # коефіцієнт згладжування (0 < alpha < 1)
        self.previous = 0
    
    def apply_filter(self, signal_data):
        result = []
        current = self.previous
        for value in signal_data:
            current = self.alpha * value + (1 - self.alpha) * current
            result.append(current)
        self.previous = current
        return result
    
    def plot_console(self):
        """Візуалізація характеристик фільтра"""
        # Імітація АЧХ
        fake_response = [math.exp(-i/10) for i in range(50)]
        print(ConsoleVisualizer.plot_ascii_chart(
            fake_response, 
            title=f"📉 RC-фільтр низьких частот (α={self.alpha})"
        ))

class BandPassFilter:
    """Смуговий фільтр на основі комбінації фільтрів"""
    
    def __init__(self, low_cutoff, high_cutoff):
        self.low_cutoff = low_cutoff
        self.high_cutoff = high_cutoff
        self.low_pass = LowPassFilter(0.1)
        self.high_pass = LowPassFilter(0.9)  # Використовуємо як high-pass
    
    def apply_filter(self, signal_data):
        # Проста імітація смугового фільтра
        low_passed = self.low_pass.apply_filter(signal_data)
        
        # High-pass ефект через віднімання
        high_passed = []
        for i in range(1, len(signal_data)):
            high_passed.append(signal_data[i] - 0.8 * signal_data[i-1])
        high_passed = [0] + high_passed  # Додаємо перший елемент
        
        # Комбінуємо
        result = []
        for i in range(len(signal_data)):
            result.append(0.7 * low_passed[i] + 0.3 * high_passed[i])
        
        return result
    
    def plot_console(self):
        """Візуалізація характеристик фільтра"""
        # Імітація смугової АЧХ
        fake_response = [0] * 20 + [1] * 20 + [0] * 20
        print(ConsoleVisualizer.plot_ascii_chart(
            fake_response, 
            title=f"📡 Смуговий фільтр ({self.low_cutoff}-{self.high_cutoff} Гц)"
        ))

class SignalGenerator:
    """Генератор тестових сигналів"""
    
    @staticmethod
    def generate_test_signal(duration=1.0, sampling_rate=1000):
        """Генерація тестового сигналу з різними частотами"""
        n_points = int(sampling_rate * duration)
        t = [i / sampling_rate for i in range(n_points)]
        
        # Сигнал з кількома частотами + шум
        signal_data = []
        for i in range(n_points):
            value = (
                math.sin(2 * math.pi * 50 * t[i]) + 
                0.7 * math.sin(2 * math.pi * 120 * t[i]) + 
                0.5 * math.sin(2 * math.pi * 200 * t[i]) +
                0.3 * random.gauss(0, 1)
            )
            signal_data.append(value)
        
        return t, signal_data
    
    @staticmethod
    def generate_noisy_signal(length=200, noise_level=0.5):
        """Генерація зашумленого сигналу"""
        signal = []
        for i in range(length):
            clean = math.sin(2 * math.pi * i / 20) + 0.5 * math.sin(2 * math.pi * i / 8)
            noisy = clean + noise_level * random.gauss(0, 1)
            signal.append(noisy)
        return signal
    
    @staticmethod
    def print_signal_info(signal_data, sampling_rate=1000):
        """Інформація про сигнал в консолі"""
        mean_val = sum(signal_data) / len(signal_data)
        std_val = MathUtils.standard_deviation(signal_data)
        
        print(f"\n📊 Інформація про сигнал:")
        print(f"   Довжина: {len(signal_data)} відліків")
        print(f"   Частота дискретизації: {sampling_rate} Гц")
        print(f"   Діапазон амплітуд: [{min(signal_data):.3f}, {max(signal_data):.3f}]")
        print(f"   Середнє: {mean_val:.3f}")
        print(f"   Стандартне відхилення: {std_val:.3f}")

class Statistics:
    """Статистичні розрахунки"""
    
    @staticmethod
    def correlation(signal1, signal2):
        """Обчислення кореляції між двома сигналами"""
        if len(signal1) != len(signal2):
            return 0
        
        n = len(signal1)
        mean1 = sum(signal1) / n
        mean2 = sum(signal2) / n
        
        numerator = sum((signal1[i] - mean1) * (signal2[i] - mean2) for i in range(n))
        denominator = math.sqrt(sum((signal1[i] - mean1)**2 for i in range(n)) * 
                               sum((signal2[i] - mean2)**2 for i in range(n)))
        
        return numerator / denominator if denominator != 0 else 0
    
    @staticmethod
    def standard_deviation(signal):
        """Стандартне відхилення"""
        return MathUtils.standard_deviation(signal)

def demonstrate_console_filters():
    """Демонстрація роботи фільтрів з консольною графікою"""
    
    print("=" * 70)
    print("🎛️  ДЕМОНСТРАЦІЯ ФІЛЬТРІВ (ПОВНІСТЮ НА PYTHON)")
    print("=" * 70)
    
    # Генерація тестового сигналу
    print("\n🔧 Генерація тестового сигналу...")
    test_signal = SignalGenerator.generate_noisy_signal(100, 0.3)
    sampling_rate = 1000
    
    SignalGenerator.print_signal_info(test_signal, sampling_rate)
    
    # 1. Гаусів фільтр
    print("\n" + "="*50)
    print("1. 🔷 ГАУСІВ ФІЛЬТР")
    print("="*50)
    
    gauss_filter = GaussianFilter(n=21, mu=0, sigma=5)
    filtered_gauss = gauss_filter.apply_filter(test_signal)
    gauss_filter.plot_console()
    
    # 2. Фільтр ковзного середнього
    print("\n" + "="*50)
    print("2. 📊 ФІЛЬТР КОВЗНОГО СЕРЕДНЬОГО")
    print("="*50)
    
    ma_filter = MovingAverageFilter(window_size=11)
    filtered_ma = ma_filter.apply_filter(test_signal)
    ma_filter.plot_console()
    
    # 3. RC-фільтр низьких частот
    print("\n" + "="*50)
    print("3. 📉 RC-ФІЛЬТР НИЗЬКИХ ЧАСТОТ")
    print("="*50)
    
    lowpass_filter = LowPassFilter(alpha=0.2)
    filtered_lowpass = lowpass_filter.apply_filter(test_signal)
    lowpass_filter.plot_console()
    
    # 4. Смуговий фільтр
    print("\n" + "="*50)
    print("4. 📡 СМУГОВИЙ ФІЛЬТР")
    print("="*50)
    
    bandpass_filter = BandPassFilter(low_cutoff=50, high_cutoff=150)
    filtered_bandpass = bandpass_filter.apply_filter(test_signal)
    bandpass_filter.plot_console()
    
    # 5. Порівняння всіх фільтрів
    print("\n" + "="*50)
    print("5. 📊 ПОРІВНЯННЯ ВСІХ ФІЛЬТРІВ")
    print("="*50)
    
    print(ConsoleVisualizer.create_ascii_comparison(
        test_signal[:40],
        [filtered_gauss[:40], filtered_ma[:40], filtered_lowpass[:40], filtered_bandpass[:40]],
        ["Гаусів", "Ковзне", "Низькі частоти", "Смуговий"]
    ))
    
    # 6. Статистика фільтрації
    print("\n" + "="*50)
    print("6. 📈 СТАТИСТИКА ФІЛЬТРАЦІЇ")
    print("="*50)
    
    def print_statistics(original, filtered, name):
        noise_reduction = Statistics.standard_deviation(original) - Statistics.standard_deviation(filtered)
        correlation = Statistics.correlation(original, filtered)
        
        print(f"\n{name}:")
        print(f"  📉 Зменшення шуму: {noise_reduction:.4f}")
        print(f"  🔗 Кореляція з вихідним: {correlation:.4f}")
        print(f"  σ Стандартне відхилення: {Statistics.standard_deviation(filtered):.4f}")
        print(f"  📏 Діапазон: [{min(filtered):.3f}, {max(filtered):.3f}]")
    
    print_statistics(test_signal, filtered_gauss, "🔷 Гаусів фільтр")
    print_statistics(test_signal, filtered_ma, "📊 Ковзне середнє")
    print_statistics(test_signal, filtered_lowpass, "📉 RC-фільтр")
    print_statistics(test_signal, filtered_bandpass, "📡 Смуговий фільтр")
    
    # 7. Ефективність фільтрації
    print("\n" + "="*50)
    print("7. 🎯 ЕФЕКТИВНІСТЬ ФІЛЬТРАЦІЇ")
    print("="*50)
    
    original_std = Statistics.standard_deviation(test_signal)
    print(f"Вихідне стандартне відхилення: {original_std:.4f}")
    
    filters_data = [
        (filtered_gauss, "Гаусів"),
        (filtered_ma, "Ковзне середнє"),
        (filtered_lowpass, "RC-фільтр"),
        (filtered_bandpass, "Смуговий")
    ]
    
    best_filter = None
    best_improvement = 0
    
    for filtered, name in filters_data:
        filtered_std = Statistics.standard_deviation(filtered)
        improvement = (original_std - filtered_std) / original_std * 100
        print(f"  {name}: {improvement:+.1f}% покращення")
        
        if improvement > best_improvement:
            best_improvement = improvement
            best_filter = name
    
    print(f"\n🏆 Найкращий фільтр: {best_filter} ({best_improvement:.1f}% покращення)")

def interactive_filter_demo():
    """Інтерактивна демонстрація з вибором параметрів"""
    
    while True:
        print("\n" + "="*70)
        print("🎮 ІНТЕРАКТИВНА ДЕМОНСТРАЦІЯ ФІЛЬТРІВ")
        print("="*70)
        print("1 - 🔷 Гаусів фільтр")
        print("2 - 📊 Фільтр ковзного середнього")
        print("3 - 📉 RC-фільтр низьких частот")
        print("4 - 📡 Смуговий фільтр")
        print("5 - 🎯 Демонстрація всіх фільтрів")
        print("6 - 🚪 Вихід")
        
        choice = input("\nОберіть опцію (1-6): ").strip()
        
        if choice == "1":
            try:
                n = int(input("Розмір фільтра (n, непарне): "))
                mu = float(input("Математичне сподівання (μ): "))
                sigma = float(input("Стандартне відхилення (σ): "))
                
                if n % 2 == 0:
                    n += 1
                    print(f"Розмір фільтра змінено на {n} (має бути непарним)")
                
                signal_data = SignalGenerator.generate_noisy_signal(80, 0.4)
                gauss_filter = GaussianFilter(n, mu, sigma)
                filtered = gauss_filter.apply_filter(signal_data)
                
                gauss_filter.plot_console()
                print(ConsoleVisualizer.create_ascii_comparison(
                    signal_data[:40], [filtered[:40]], ["Гаусів"]
                ))
                
            except ValueError:
                print("❌ Помилка: введіть коректні числові значення!")
        
        elif choice == "2":
            try:
                window = int(input("Розмір вікна: "))
                signal_data = SignalGenerator.generate_noisy_signal(80, 0.4)
                ma_filter = MovingAverageFilter(window_size=window)
                filtered = ma_filter.apply_filter(signal_data)
                
                ma_filter.plot_console()
                print(ConsoleVisualizer.create_ascii_comparison(
                    signal_data[:40], [filtered[:40]], ["Ковзне середнє"]
                ))
                
            except ValueError:
                print("❌ Помилка: введіть коректне числове значення!")
        
        elif choice == "3":
            try:
                alpha = float(input("Коефіцієнт згладжування (0.1-0.9): "))
                signal_data = SignalGenerator.generate_noisy_signal(80, 0.4)
                lowpass_filter = LowPassFilter(alpha=alpha)
                filtered = lowpass_filter.apply_filter(signal_data)
                
                lowpass_filter.plot_console()
                print(ConsoleVisualizer.create_ascii_comparison(
                    signal_data[:40], [filtered[:40]], ["RC-фільтр"]
                ))
                
            except ValueError:
                print("❌ Помилка: введіть коректне числове значення!")
        
        elif choice == "4":
            try:
                low = float(input("Нижня частота зрізу: "))
                high = float(input("Верхня частота зрізу: "))
                signal_data = SignalGenerator.generate_noisy_signal(80, 0.4)
                bandpass_filter = BandPassFilter(low_cutoff=low, high_cutoff=high)
                filtered = bandpass_filter.apply_filter(signal_data)
                
                bandpass_filter.plot_console()
                print(ConsoleVisualizer.create_ascii_comparison(
                    signal_data[:40], [filtered[:40]], ["Смуговий"]
                ))
                
            except ValueError:
                print("❌ Помилка: введіть коректні числові значення!")
        
        elif choice == "5":
            demonstrate_console_filters()
        
        elif choice == "6":
            print("👋 Вихід з програми.")
            break
        
        else:
            print("❌ Неправильний вибір! Спробуйте ще раз.")

if __name__ == "__main__":
    print("🎛️  ФІЛЬТРИ СИГНАЛІВ - ПОВНІСТЮ НА ВБУДОВАНОМУ PYTHON")
    print("=" * 70)
    print("✅ Жодних зовнішніх залежностей!")
    print("✅ Тільки вбудовані бібліотеки!")
    print("✅ Повна консольна візуалізація!")
    print("=" * 70)
    
    # Автоматична демонстрація
    demonstrate_console_filters()
    
    # Інтерактивний режим
    interactive_filter_demo()