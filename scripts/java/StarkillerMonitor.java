package scripts.java;

import java.io.BufferedReader;
import java.io.FileWriter;
import java.io.IOException;
import java.io.InputStreamReader;
import java.io.PrintWriter;
import java.net.HttpURLConnection;
import java.net.InetSocketAddress;
import java.net.Socket;
import java.net.URI;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;

/**
 * Starkiller Java Environment & Service Monitor
 * Versi: 2026.12.08 (Unified & Fixed)
 */
public class StarkillerMonitor {

    private static final String DEFAULT_API_URL = "http://localhost:1337/api/version";
    private static final String FRONTEND_HOST = "localhost";
    private static final int FRONTEND_PORT = 5173;
    private static final int API_PORT = 1337;
    private static final String LOG_FILE = "logs/starkiller_java.log";
    private static final DateTimeFormatter FORMATTER = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss");

    public static void main(String[] args) {
        boolean daemonMode = false;
        int intervalSeconds = 30;
        String targetEndpoint = DEFAULT_API_URL;

        // Parsing argumen (mendukung --daemon, --interval, maupun custom URL seperti skrip kedua)
        for (int i = 0; i < args.length; i++) {
            if ("--daemon".equals(args[i])) {
                daemonMode = true;
            } else if ("--interval".equals(args[i]) && i + 1 < args.length) {
                try {
                    intervalSeconds = Integer.parseInt(args[++i]);
                } catch (NumberFormatException ignored) {
                }
            } else if (args[i].startsWith("http://") || args[i].startsWith("https://")) {
                targetEndpoint = args[i];
            }
        }

        ensureLogDir();
        log("INFO", "=== Starkiller Java Environment Monitor ===");
        logSystemInfo(targetEndpoint);

        if (daemonMode) {
            log("INFO", "Berjalan dalam mode daemon (interval: " + intervalSeconds + "s)");
            while (true) {
                runChecks(targetEndpoint);
                try {
                    Thread.sleep(intervalSeconds * 1000L);
                } catch (InterruptedException e) {
                    log("INFO", "Monitor dihentikan.");
                    Thread.currentThread().interrupt();
                    break;
                }
            }
        } else {
            runChecks(targetEndpoint);
            log("INFO", "[✓] Pengecekan Java Monitor selesai.");
        }
    }

    private static void runChecks(String endpoint) {
        checkPort("Frontend Vite", FRONTEND_HOST, FRONTEND_PORT);
        checkPort("Backend API Socket", FRONTEND_HOST, API_PORT);
        checkApiEndpoint(endpoint);
    }

    private static void logSystemInfo(String endpoint) {
        String os = System.getProperty("os.name");
        String arch = System.getProperty("os.arch");
        String javaVer = System.getProperty("java.version");
        long maxMemMB = Runtime.getRuntime().maxMemory() / (1024 * 1024);

        log("INFO", String.format("OS: %s (%s) | Java: %s | Max Heap: %d MB", os, arch, javaVer, maxMemMB));
        log("INFO", "Target Host  : " + endpoint);
    }

    private static void checkPort(String serviceName, String host, int port) {
        try (Socket socket = new Socket()) {
            socket.connect(new InetSocketAddress(host, port), 2000);
            log("OK", String.format("%s aktif di %s:%d", serviceName, host, port));
        } catch (IOException e) {
            log("WARN", String.format("%s tidak merespons di %s:%d", serviceName, host, port));
        }
    }

    private static void checkApiEndpoint(String endpointUrl) {
        HttpURLConnection conn = null;
        try {
            // Menggunakan URI.create().toURL() agar tidak terkena warning deprecated di Java 20+
            conn = (HttpURLConnection) URI.create(endpointUrl).toURL().openConnection();
            conn.setRequestMethod("GET");
            conn.setConnectTimeout(3000);
            conn.setReadTimeout(3000);

            int status = conn.getResponseCode();
            if (status == 200) {
                StringBuilder body = new StringBuilder();
                try (BufferedReader reader = new BufferedReader(new InputStreamReader(conn.getInputStream()))) {
                    String line;
                    while ((line = reader.readLine()) != null) {
                        body.append(line);
                    }
                }
                log("OK", "Status HTTP  : " + status + " | Response: " + body.toString().trim());
            } else {
                log("WARN", "Status HTTP  : " + status);
            }
        } catch (Exception e) {
            log("WARN", "Status Koneksi: Offline / Belum dijalankan (" + endpointUrl + ")");
        } finally {
            if (conn != null) {
                conn.disconnect();
            }
        }
    }

    private static void ensureLogDir() {
        try {
            Path logPath = Paths.get("logs");
            if (!Files.exists(logPath)) {
                Files.createDirectories(logPath);
            }
        } catch (IOException e) {
            System.err.println("Gagal membuat direktori logs: " + e.getMessage());
        }
    }

    private static void log(String level, String message) {
        String timestamp = LocalDateTime.now().format(FORMATTER);
        String line = String.format("%s [%s] %s", timestamp, level, message);
        System.out.println(line);

        try (PrintWriter out = new PrintWriter(new FileWriter(LOG_FILE, true))) {
            out.println(line);
        } catch (IOException ignored) {
        }
    }
}
