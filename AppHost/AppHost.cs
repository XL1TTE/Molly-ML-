var builder = DistributedApplication.CreateBuilder(args);

var backend = builder.AddUvicornApp(
    name: "backend",
    appDirectory: "../src/backend",
    app: "src.presentation.main:app")
    .WithHttpEndpoint(targetPort: 8000, env: "PORT");

builder.AddViteApp("frontend", "../src/frontend")
    .WaitFor(backend)
    .WithReference(backend)
    .WithHttpEndpoint(env: "PORT")
    .WithEnvironment("VITE_API_BASE", backend.GetEndpoint("http"));

builder.Build().Run();
