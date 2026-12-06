# ATİ fan testi

Bu STM32CubeIDE projesi, NUCLEO-F302R8 kartının D6 çıkışında (PB10, TIM2_CH3) 25 kHz PWM üretir. Fanın PWM girişindeki varsayılan görev döngüsü %25'tir. Kod, kontrol sinyalini tersleyen BC337 bağlantısıyla kullanılmak üzere hazırlanmıştır. [%25 testinin kaynak kodu](Core/Src/main.c) · [NUCLEO-64 kart kılavuzu](https://www.st.com/resource/en/user_manual/um1724-stm32-nucleo64-boards-mb1136-stmicroelectronics.pdf)

## Derleme

Tüm depoyu indir veya klonla. Proje, yanındaki `F302R8_AtiV1` klasöründeki CMSIS başlıklarını kullanır. STM32CubeIDE'de **File → Import → General → Existing Projects into Workspace** yoluyla `ATI_Fan_Test` klasörünü mevcut konumundan içe aktar ve **Project → Build Project** ile derle.

Kademeli test için `main.c` dosyasındaki `duty_steps` dizisini `{100U, 70U, 40U}` olarak değiştirip yeniden derle. Bu ayarda sırasıyla %100, %70 ve %40 PWM uygulanır. Her kademe 5 saniye sürer.
